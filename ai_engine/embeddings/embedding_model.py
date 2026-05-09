from sentence_transformers import SentenceTransformer
import numpy as np

########################################################
# 🚀 SAFE MODEL LOAD
########################################################

model = None

try:
    print("🚀 Loading embedding model...")

    model = SentenceTransformer(
        "all-MiniLM-L6-v2",
        cache_folder="./models"
    )

    print("✅ Embedding model loaded")

except Exception as e:

    print("❌ Embedding model failed:", str(e))

    model = None


########################################################
# 🚀 SAFE EMBEDDINGS
########################################################
def get_embeddings(texts):

    ####################################################
    # 🔥 FALLBACK MODE
    ####################################################
    if model is None:

        print("⚠️ Using fallback embeddings")

        return np.random.rand(len(texts), 384)

    ####################################################
    # ✅ NORMAL MODE
    ####################################################
    try:

        embeddings = model.encode(
            texts,
            convert_to_numpy=True
        )

        return embeddings

    except Exception as e:

        print("❌ Encoding failed:", str(e))

        ################################################
        # 🔥 FALLBACK
        ################################################
        return np.random.rand(len(texts), 384)