import json

def extract_dax_defines(file_name: str) -> list:
    query_texts = []
    with open(file_name, 'r') as file:
        data: dict | None = json.load(file)
        if data is None:
            return []
        events = data.get("events", [])
        for i in events:
            if "metrics" in i:
                metrics = i['metrics']
                if "QueryText" in metrics and "ORDER" not in metrics["QueryText"] and "color".lower() not in metrics["QueryText"].lower():
                    query_texts.append(metrics["QueryText"])
    
    return query_texts

def convert_defines_to_functions(define_str: str) -> str:
    function_name = define_str.split("\", IGNORE")[0].split("\"")[-1]
    first_line = f"FUNCTION {function_name} = (Period: STRING, MonthYear: STRING) => "
    return (define_str.replace("DEFINE", first_line).replace("{\"Last 3 Years\"}", "{Period}").replace("{\"Jan-26\"}", "{MonthYear}").replace("EVALUATE", "RETURN"), function_name)
    
    
lines_to_write = []
function_names = []
for i in extract_dax_defines("Performance/1.KPI.json"):
    # lines_to_write.append(i + "\n\n" + convert_defines_to_functions(i) +"\n\n\n--------------------------\n\n\n")
    query, function_name = convert_defines_to_functions(i)
    lines_to_write.append(query)
    function_names.append(function_name)

periods = ["Month"]#, "YTD", "Last 3 Years", "Month"]
monthYears = [#"Jul-23",
# "Aug-23",
# "Sep-23",
# "Oct-23",
# "Nov-23",
# "Dec-23",
# "Jan-24",
# "Feb-24",
# "Mar-24",
# "Apr-24",
# "May-24",
# "Jun-24",
# "Jul-24",
# "Aug-24",
# "Sep-24",
# "Oct-24",
# "Nov-24",
# "Dec-24",
"Jan-25"
# "Feb-25",
# "Mar-25",
# "Apr-25",
# "May-25",
# "Jun-25",
# "Jul-25",
# "Aug-25",
# "Sep-25",
# "Oct-25",
# "Nov-25",
# "Dec-25",
# "Jan-26",
# "Feb-26",
# "Mar-26"]
]
function_calls = []

for period in periods:
    for monthyear in monthYears:
        for fn in function_names:
            function_calls.append(f'{fn}("{period}", "{monthyear}")')


with open("YennaDaVazhkai.txt", "w") as a:
    a.write("DEFINE\n" + "\n".join(lines_to_write)+ "\nEVALUATE\n{"+ ",\n".join(function_calls) + "}")
