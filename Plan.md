# Using Performance Analysis				
1. Export Performance				
2. Name the visual in selection tab				
We get the visual type and name as a mapping from the user and then we search for it from the performance analysis data.
In the performance analysis data, we can see something like:
```
    name: Visual Container Lifecycle:
    id: $VCL_id
    metrics:
        visualType: $visual_type
        visualTitle: $visual_name
```
The "id" present in this object is the required for getting respective visual's query.
We can chain up from the DAX query to check if it belongs to this visual like:
```
name: Execute DAX Query
id: $ExecDaxQuery_ID
parent_id: $ExecSemanticQuery_ID

// search with $ExecSemanticQuery_ID:
name: "Execute Semantic Query"
id: $ExecSemanticQuery_ID
parent_id: $Query_ID

// search with $Query_ID
name: "Query"
id: $Query_ID
parent_id: $VCL_ID

// search with $VCL_ID
name: Visual Container Lifecycle
id: $VCL_ID
```
The continous searching for parent like this will be resource consuming. So, we can iterate once completely over the json file, and populate a dictionary that will contain.
Visual Name -> VCL_ID
VCL_ID -> Query_ID
Query_ID -> ExecSemanticQuery_ID
ExecSemanticQuery_ID -> ExecSemanticQuery_ID
This mapping should reduce the search time with the time complexity of O(1) as its linear.
We expect the user to provide us with unique Visual Names.
