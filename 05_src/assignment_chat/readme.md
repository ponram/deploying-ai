# assignment_chat implementation

This chat application can be used for obtaining web-site details of universities across the world.
The application makes use of the free "University Listing API" as backend to get web-site and location details.
The application also provide details on University rankings (for Americas only due to size constraints)
University rankings are obtained via a semantic search using the stored embeddings.

# Some sample questions to ask:
where is university of ottowa located?
What is the ranking for University of Waterloo?

# Embeddings for university rankings
The json file qs_university_embeddings.json contains the embeddings generated one-time from generat_embeddings.py using OpenAI's text-embedding-3-small model. 
Embeddings are consumed by the application via univ_rank_embeddings.pye