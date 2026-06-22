import json

file_name = "./Performance/Test2.json"


def create_mappings(perf_data: dict, mappings: list[str]):    
    map_1 = {}
    map_2 = {}
    map_3 = {}
    map_4 = {}

    if "events" not in perf_data:
        raise Exception("Entity not found")
    
    for i in perf_data["events"]:
        if (visual := i.get("name", "")) == "Visual Container Lifecycle":
            if (name := i.get("metrics").get("visualTitle")):
                map_1[name] = i.get("id")
        
        if (query := i.get("name", "")) == "Query":
            map_2[i.get("parentId")] = i.get("id")
        
        if (sem_q := i.get("name", "")) == "Execute Semantic Query":
            map_3[i.get("parentId")] = i.get("id")
        
        if (dax_q := i.get("name", "")) == "Execute DAX Query":
            map_4[i.get("parentId")] = i.get("metrics").get("QueryText")
    
    final_map = {}
    for visual_name in map_1:
        if visual_name in mappings:
            if (m1:=map_1.get(visual_name)):
                if (m2:=map_2.get(m1)):
                    if (m3:=map_3.get(m2)):
                        if (m4:=map_4.get(m3)):
                            final_map[visual_name] = m4

    return final_map


def parse_defines(data: dict):
    ...


with open("./Performance/Test3.json", "rb") as _f:
    # print(_f.read())
    data = json.loads(_f.read())
    print(create_mappings(data, ["Revenue KPI", "Avg Revenue Per Project KPI"]))
