import re
from sambat import date as BSDate

NEPALI_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")

def parse_bs_date(value):
    if value is None:
        raise ValueError("विक्रम संवत्को मिति आवश्यक छ।")

    text = str(value).strip().translate(NEPALI_DIGITS)
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", text):
        raise ValueError("मिति YYYY-MM-DD ढाँचामा हुनुपर्छ।")

    year, month, day = map(int, text.split("-"))
    if not 1975 <= year <= 2083:
        raise ValueError("प्रमाणित विक्रम संवत् मिति सीमा १९७५ देखि २०८३ सम्म हो।")

    try:
        bs = BSDate(year, month, day)
        ad = bs.to_gregorian()
    except Exception as exc:
        raise ValueError("दिइएको विक्रम संवत् मिति मान्य छैन।") from exc

    return f"{year:04d}-{month:02d}-{day:02d}", ad
