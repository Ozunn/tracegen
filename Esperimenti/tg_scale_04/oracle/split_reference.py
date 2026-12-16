"""Reference oracle for exact 3-part cuts, not a linguistic verifier."""
from itertools import combinations
import re


def exact_cuts(text):
    """Yield offsets of separator spaces and exact parts; never normalize source.

    Assumes canonical input already has single spaces between words. On a
    noncanonical source, no cuts are issued; request a versioned Alias first.
    A punctuation-only run is not an orthographic word and is not split off.
    """
    if not isinstance(text, str) or not text or ' '.join(text.split()) != text:
        return
    boundaries = []
    for match in re.finditer(' ', text):
        i = match.start()
        left = text[:i].rsplit(' ', 1)[-1]
        right = text[i+1:].split(' ', 1)[0]
        if any(c.isalnum() for c in left) and any(c.isalnum() for c in right):
            boundaries.append(i)
    for i, j in combinations(boundaries, 2):
        parts = (text[:i], text[i+1:j], text[j+1:])
        assert all(parts) and ' '.join(parts) == text
        yield {'offsets': [i, j], 'parts': list(parts), 'state': 'CANDIDATE'}


if __name__ == '__main__':
    text = "L'attenzione può cambiare il valore di un incontro."
    cuts = list(exact_cuts(text))
    assert len(cuts) == 21
    assert all(' '.join(row['parts']) == text for row in cuts)
    assert list(exact_cuts('una  frase valida')) == []
    assert list(exact_cuts('due parole')) == []
    assert len(list(exact_cuts('Una scelta attenta.'))) == 1
    assert len(list(exact_cuts('Un gesto - una scelta.'))) == 1
    print('OK: exact cuts, apostrophe, whitespace, punctuation, boundary count.')
