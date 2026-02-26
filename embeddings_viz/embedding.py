import numpy as np
import matplotlib.pyplot as plt


# =====================================================
# EMBEDDING LAYER
# =====================================================

class Embedding:
    """
    Simple embedding layer implemented using NumPy.

    Converts token indices -> dense vectors.
    """

    def __init__(self, vocab_size, embedding_dim=8):
        self.vocab_size = vocab_size
        self.embedding_dim = embedding_dim

        # Random initialization
        self.embedding_matrix = np.random.randn(vocab_size, embedding_dim) * 0.01

        # Make PAD embedding zero (important)
        self.embedding_matrix[0] = np.zeros(embedding_dim)

    def forward(self, indices):
        """
        Lookup embeddings for token indices.

        indices shape -> (sequence_length)
        output shape  -> (sequence_length, embedding_dim)
        """
        return self.embedding_matrix[indices]


# =====================================================
# HEATMAP VISUALIZATION
# =====================================================

def plot_embedding_heatmap(embedding_matrix):
    """
    Visualize embedding matrix as heatmap.
    Rows = words
    Columns = embedding features
    """

    plt.figure(figsize=(8, 6))
    plt.imshow(embedding_matrix)
    plt.colorbar()
    plt.title("Embedding Matrix Heatmap")
    plt.xlabel("Embedding Dimension")
    plt.ylabel("Word Index")
    plt.show()


# =====================================================
# PCA DIMENSION REDUCTION (NUMPY ONLY)
# =====================================================

def pca_reduce(X, n_components=2):
    """
    Reduce high-dimensional embeddings to 2D.
    """

    # Center data
    X_centered = X - np.mean(X, axis=0)

    # Covariance matrix
    cov = np.cov(X_centered.T)

    # Eigen decomposition
    eigenvalues, eigenvectors = np.linalg.eig(cov)

    # Sort by importance
    idx = np.argsort(eigenvalues)[::-1]
    eigenvectors = eigenvectors[:, idx]

    return X_centered @ eigenvectors[:, :n_components]


# =====================================================
# 2D WORD VISUALIZATION
# =====================================================

def plot_embeddings_2d(embedding_matrix, vocab):
    """
    Plot word vectors in 2D using PCA.
    """

    reduced = pca_reduce(embedding_matrix)

    plt.figure(figsize=(8, 6))

    for word, idx in vocab.items():
        if word == "<PAD>":
            continue

        x, y = reduced[idx].real  # real part if complex
        plt.scatter(x, y)
        plt.text(x, y, word)

    plt.title("Word Embeddings in 2D Space")
    plt.show()


# =====================================================
# COSINE SIMILARITY
# =====================================================

def cosine_similarity(a, b):
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-8)


def show_word_similarity(word, embedding_matrix, vocab):
    """
    Show similarity of one word with all others.
    """

    target_vec = embedding_matrix[vocab[word]]

    print("\nSimilarity with:", word)
    print("-" * 30)

    for w, idx in vocab.items():
        if w == word:
            continue

        sim = cosine_similarity(target_vec, embedding_matrix[idx])
        print(f"{w:12s} → {sim:.3f}")


# =====================================================
# DEMO PIPELINE (RUN FILE DIRECTLY)
# =====================================================

if __name__ == "__main__":

    # ----- Toy vocabulary (same style as tokenizer.py) -----
    vocab = {
        "<PAD>": 0,
        "dog": 1,
        "runs": 2,
        "fast": 3,
        "puppy": 4,
        "quickly": 5,
        "machine": 6,
        "learning": 7,
        "is": 8,
        "powerful": 9,
        "ai": 10,
        "transforming": 11,
        "world": 12
    }

    vocab_size = len(vocab)
    embedding_dim = 8

    # ----- Create embedding layer -----
    embedding = Embedding(vocab_size, embedding_dim)

    print("Embedding matrix shape:", embedding.embedding_matrix.shape)

    # ----- Example input sequence -----
    sample_indices = [vocab["dog"], vocab["runs"], vocab["fast"], 0, 0]

    embedded_output = embedding.forward(sample_indices)

    print("\nSample input indices:", sample_indices)
    print("Embedded output shape:", embedded_output.shape)
    print("Embedded vectors:\n", embedded_output)

    # ----- Visualizations -----
    plot_embedding_heatmap(embedding.embedding_matrix)
    plot_embeddings_2d(embedding.embedding_matrix, vocab)

    # ----- Similarity check -----
    show_word_similarity("dog", embedding.embedding_matrix, vocab)
