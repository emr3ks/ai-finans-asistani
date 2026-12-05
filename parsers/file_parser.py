from pathlib import Path
from typing import Union

import pandas as pd


def dosya_metni_oku(dosya: Union[object, str, Path]) -> str:
    """Yüklenen dosya veya dosya yolunu uzantısına göre ham metne dönüştürür."""
    if hasattr(dosya, "name"):
        ad = dosya.name
        dosya_bayi = dosya.getvalue()
    else:
        yol = Path(dosya)
        ad = yol.name
        dosya_bayi = yol.read_bytes()

    uzanti = ad.lower().rsplit(".", 1)[-1]

    if uzanti in {"png", "jpg", "jpeg"}:
        import easyocr
        from PIL import Image
        import io

        reader = easyocr.Reader(["tr", "en"], gpu=False)
        image = Image.open(io.BytesIO(dosya_bayi)).convert("RGB")
        satirlar = reader.readtext(image, detail=0)
        return "\n".join(satirlar)

    if uzanti == "pdf":
        import pdfplumber
        import io

        metinler = []
        with pdfplumber.open(io.BytesIO(dosya_bayi)) as pdf:
            for sayfa in pdf.pages:
                metinler.append(sayfa.extract_text() or "")
        return "\n".join(metinler)

    if uzanti == "xlsx":
        import io
        df = pd.read_excel(io.BytesIO(dosya_bayi))
        return df.to_csv(index=False)

    if uzanti == "csv":
        import io
        df = pd.read_csv(io.BytesIO(dosya_bayi))
        return df.to_csv(index=False)

    raise ValueError(f"Desteklenmeyen dosya türü: .{uzanti}")
