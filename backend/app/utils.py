import pysbd

_segmenter = pysbd.Segmenter(language="en", clean=False)

def _locate_sentences(text: str, sentences: list[str]) -> list[tuple[int, int]]:
    offsets = []
    cursor = 0
    for s in sentences:
        idx = text.find(s, cursor)
        if idx == -1:
            idx = cursor
        start = idx
        end = idx + len(s)
        offsets.append((start, end))
        cursor = end
    return offsets


def _split_long_sentence(sentence: str, start_char: int, sentence_idx: int, chunk_size: int) -> list[dict]:
    pieces = []
    pos = 0
    n = len(sentence)
    while pos < n:
        end = min(pos + chunk_size, n)
        piece_text = sentence[pos:end].strip()
        if piece_text:
            pieces.append({
                "text": piece_text,
                "start_sentence": sentence_idx,
                "end_sentence": sentence_idx,
                "start_char": start_char + pos,
                "end_char": start_char + end,
            })
        pos = end
    return pieces


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> list[dict]:
    text = text.strip()
    if not text:
        return [{"text": "", "start_sentence": 0, "end_sentence": 0, "start_char": 0, "end_char": 0}]

    raw_sentences = [s for s in _segmenter.segment(text) if s.strip()]
    if not raw_sentences:
        return [{"text": text, "start_sentence": 0, "end_sentence": 0, "start_char": 0, "end_char": len(text)}]

    offsets = _locate_sentences(text, raw_sentences)
    sentences = [s.strip() for s in raw_sentences]

    chunks: list[dict] = []
    current_group: list[tuple[int, str, int, int]] = []
    current_len = 0

    i = 0
    while i < len(sentences):
        sentence = sentences[i]
        s_start, s_end = offsets[i]

        if not current_group and len(sentence) > chunk_size:
            chunks.extend(_split_long_sentence(sentence, s_start, i, chunk_size))
            i += 1
            continue

        projected_len = current_len + (1 if current_group else 0) + len(sentence)

        if current_group and projected_len > chunk_size:
            # close the current chunk
            chunk_sentence_indices = [g[0] for g in current_group]
            chunk_texts = [g[1] for g in current_group]
            chunks.append({
                "text": " ".join(chunk_texts),
                "start_sentence": chunk_sentence_indices[0],
                "end_sentence": chunk_sentence_indices[-1],
                "start_char": current_group[0][2],
                "end_char": current_group[-1][3],
            })

            overlap_group = []
            overlap_len = 0
            for g in reversed(current_group[1:] or []):
                if overlap_len + len(g[1]) > overlap and overlap_group:
                    break
                overlap_group.insert(0, g)
                overlap_len += len(g[1])

            current_group = overlap_group
            current_len = sum(len(g[1]) for g in current_group)
            continue

        current_group.append((i, sentence, s_start, s_end))
        current_len = projected_len
        i += 1

    if current_group:
        chunk_sentence_indices = [g[0] for g in current_group]
        chunk_texts = [g[1] for g in current_group]
        chunks.append({
            "text": " ".join(chunk_texts),
            "start_sentence": chunk_sentence_indices[0],
            "end_sentence": chunk_sentence_indices[-1],
            "start_char": current_group[0][2],
            "end_char": current_group[-1][3],
        })

    return chunks