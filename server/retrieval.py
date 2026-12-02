import math

def dot_product(vector_1, vector_2):
    number_1 = vector_1[0] * vector_2[0]
    number_2 = vector_1[1] * vector_2[1]
    return number_1 + number_2

def magnitude(vector):
    return math.sqrt(dot_product(vector, vector))

def cosine_similarity(vector_1, vector_2):

    return dot_product(vector_1, vector_2) / (magnitude(vector_1) * magnitude(vector_2))