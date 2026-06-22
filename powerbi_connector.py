"""
pbi_dax_runner.py

Discovers running Power BI Desktop instances and runs DAX queries
against their embedded local Analysis Services engine (msmdsrv.exe) -
the same mechanism DAX Studio, Tabular Editor, and Measure Killer use.

Windows only (Power BI Desktop and ADOMD.NET are Windows-only).

Setup:
    pip install psutil pywin32 pyadomd pandas

You also need the ADOMD.NET client library on the machine. If you have
SQL Server Management Studio or Visual Studio's Analysis Services tools
installed, it's already there - look for a folder like:
    C:\\Program Files\\Microsoft.NET\\ADOMD.NET\\160
Otherwise, search Microsoft's site for "Microsoft ADOMD.NET" (it ships
as part of the SQL Server Feature Pack and installs standalone, no
need for a full SQL Server install). Update ADOMD_PATH below to match
whatever version folder you end up with.
"""

import sys
import psutil
import pandas as pd

ADOMD_PATH = r"C:\Program Files\Microsoft.NET\ADOMD.NET\160"
sys.path.append(ADOMD_PATH)

from pyadomd import Pyadomd  # noqa: E402  (must come after sys.path append)

try:
    import win32gui
    import win32process
    HAVE_WIN32 = True
except ImportError:
    HAVE_WIN32 = False


def _window_title_for_pid(pid):
    """Best-effort lookup of the visible window title for a PBIDesktop.exe process,
    so the user can tell which open file is which (e.g. 'Sales Report - Power BI Desktop')."""
    if not HAVE_WIN32:
        return None
    titles = []

    def callback(hwnd, _):
        if win32gui.IsWindowVisible(hwnd) and win32gui.GetWindowTextLength(hwnd) > 0:
            _, found_pid = win32process.GetWindowThreadProcessId(hwnd)
            if found_pid == pid:
                titles.append(win32gui.GetWindowText(hwnd))
        return True

    win32gui.EnumWindows(callback, None)
    return titles[0] if titles else None


def _listening_port(pid):
    """Return the TCP port a process is listening on - this is msmdsrv's local AS server port."""
    proc = psutil.Process(pid)
    try:
        conns = proc.net_connections(kind="inet")  # psutil >= 6.0
    except AttributeError:
        conns = proc.connections(kind="inet")  # older psutil fallback
    for c in conns:
        if c.status == psutil.CONN_LISTEN:
            return c.laddr.port
    return None


def discover_open_pbi_files():
    """Find every open Power BI Desktop file and the port its local AS engine is on."""
    instances = []
    for proc in psutil.process_iter(["pid", "name"]):
        if (proc.info["name"] or "").lower() != "pbidesktop.exe":
            continue
        pbi_pid = proc.info["pid"]
        title = _window_title_for_pid(pbi_pid)
        try:
            children = psutil.Process(pbi_pid).children(recursive=True)
        except psutil.NoSuchProcess:
            continue
        for child in children:
            if child.name().lower() == "msmdsrv.exe":
                port = _listening_port(child.pid)
                if port:
                    instances.append({
                        "pbi_pid": pbi_pid,
                        "title": title,
                        "msmdsrv_pid": child.pid,
                        "port": port,
                    })
    return instances


def run_dax_query(port: int, dax_query: str) -> pd.DataFrame:
    """Execute a DAX query against the local Power BI instance listening on the given port."""
    conn_str = f"Provider=MSOLAP;Data Source=localhost:{port};"
    with Pyadomd(conn_str) as conn:
        with conn.cursor().execute(dax_query) as cur:
            rows = cur.fetchall()
            columns = [c.name for c in cur.description]
    return pd.DataFrame(rows, columns=columns)


if __name__ == "__main__":
    instances = discover_open_pbi_files()

    if not instances:
        print("No open Power BI Desktop files found. Make sure a pbix is open first.")
        sys.exit(1)

    print("Open Power BI Desktop instances:")
    for i, inst in enumerate(instances):
        print(f"  [{i}] {inst['title']}  (localhost:{inst['port']})")

    # choice = int(input("Pick an instance: "))
    # target = instances[choice]

    # Example query - swap in whatever DAX you need
    # query = """
    # EVALUATE
    #     TOPN(10, INFO.MEASURES(), [Name])
    # """

    # df = run_dax_query(target["port"], query)
    # print(df)