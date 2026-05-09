import numpy as np

def cosine_similarity(vec, matrix):
    if len(matrix) == 0:
        return []
    
    return np.dot(matrix, vec) / (
        np.linalg.norm(matrix, axis=1) * np.linalg.norm(vec)
    )