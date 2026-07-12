import pysbd

_segmenter = pysbd.Segmenter(language="en", clean=False)

def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> list[str]:
    text = text.strip()
    if not text:
        return [""]

    sentences = [s.strip() for s in _segmenter.segment(text) if s.strip()]

    if not sentences:
        return [text]

    chunks = []
    current_chunk_sentences: list[str] = []
    current_len = 0

    i = 0
    while i < len(sentences):
        sentence = sentences[i]
        if not current_chunk_sentences and len(sentence) > chunk_size:
            chunks.append(sentence)
            i += 1
            continue

        projected_len = current_len + (1 if current_chunk_sentences else 0) + len(sentence)

        if current_chunk_sentences and projected_len > chunk_size:
            chunks.append(" ".join(current_chunk_sentences))
            overlap_sentences = []
            overlap_len = 0
            for s in reversed(current_chunk_sentences[1:] or []):
                if overlap_len + len(s) > overlap and overlap_sentences:
                    break
                overlap_sentences.insert(0, s)
                overlap_len += len(s)

            current_chunk_sentences = overlap_sentences
            current_len = sum(len(s) for s in current_chunk_sentences)
            # do NOT advance i - retry adding this sentence to the fresh chunk
            continue

        # add sentence to current chunk
        current_chunk_sentences.append(sentence)
        current_len = projected_len
        i += 1

    if current_chunk_sentences:
        chunks.append(" ".join(current_chunk_sentences))

    return chunks