import numpy as np


# ==============================
# 1. TOY DATASET
# ==============================

sentences = [
    "dog runs fast",
    "puppy runs quickly",
    "machine learning is powerful",
    "AI is transforming world",
    "pizza tastes good",
    "sky is blue"
]


# ==============================
# 2. TOKENIZER
# ==============================

def tokenize(text: str):
    """
    Convert text -> list of tokens.
    Simple lowercase + split tokenizer.
    """
    return text.lower().split()


# ==============================
# 3. BUILD VOCABULARY
# ==============================

def build_vocab(sentences):
    """
    Build mapping:
    word -> index
    Index 0 reserved for padding.
    """
    vocab = {"<PAD>": 0}
    idx = 1

    for sentence in sentences:
        tokens = tokenize(sentence)
        for token in tokens:
            if token not in vocab:
                vocab[token] = idx
                idx += 1

    return vocab


# ==============================
# 4. ENCODE SENTENCE -> INDICES
# ==============================

def encode(sentence, vocab):
    """
    Convert tokens -> integer indices.
    """
    tokens = tokenize(sentence)
    return [vocab[token] for token in tokens]


# ==============================
# 5. PAD SEQUENCE
# ==============================

MAX_LEN = 6

def pad(sequence, max_len=MAX_LEN):
    """
    Make all sequences same length.
    """
    if len(sequence) > max_len:
        return sequence[:max_len]  # truncate if longer

    return sequence + [0] * (max_len - len(sequence))


# ==============================
# 6. FULL DATA PIPELINE
# ==============================

def process_dataset(sentences, vocab):
    """
    Show transformation at each step.
    Returns padded dataset.
    """
    processed = []

    print("\n===== DATA PROCESSING PIPELINE =====")

    for s in sentences:
        tokens = tokenize(s)
        indices = encode(s, vocab)
        padded = pad(indices)

        print("\nSentence:", s)
        print("Tokens  :", tokens)
        print("Indices :", indices)
        print("Padded  :", padded)

        processed.append(padded)

    return processed


# ==============================
# 7. MATRIX VISUALIZATION
# ==============================

def visualize_matrix(data):
    """
    Show final matrix given to neural network.
    """
    X = np.array(data)

    print("\n===== FINAL INPUT MATRIX =====")
    print("Shape:", X.shape)
    print(X)

    return X


# ==============================
# MAIN EXECUTION
# ==============================

if __name__ == "__main__":

    # Step 1 — Show tokenization
    print("===== TOKENIZATION =====")
    for s in sentences:
        print(s, "→", tokenize(s))

    # Step 2 — Build vocabulary
    vocab = build_vocab(sentences)

    print("\n===== VOCABULARY =====")
    print(vocab)
    print("Vocabulary size:", len(vocab))

    # Step 3 — Process dataset
    data = process_dataset(sentences, vocab)

    # Step 4 — Visualize matrix
    X = visualize_matrix(data)
