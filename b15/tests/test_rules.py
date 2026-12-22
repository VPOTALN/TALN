from src.rules import check

def verdicts(q, t):
    return [v for _, v, _ in check(q, t)]

def test_accessoire_est_complement():
    assert verdicts("iphone 13", "Case for iPhone 13") == ["C"]

def test_accessoire_demande_nest_pas_filtre():
    assert verdicts("iphone 13 case", "Slim case for iPhone 13") == []

def test_mesure_incompatible():
    assert verdicts("64gb usb drive", "16GB USB drive") == ["I"]
    assert verdicts("64gb usb drive", "64 GB USB drive") == []

def test_exclusion():
    assert verdicts("headphones without bluetooth", "Bluetooth headphones") == ["I"]
    assert verdicts("headphones without bluetooth", "Wired headphones, no Bluetooth") == []
