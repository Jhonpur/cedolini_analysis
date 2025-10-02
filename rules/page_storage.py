import pdfplumber
from pathlib import Path

# ---------------- CONFIG ----------------
RULES_PATH = Path("../dataset/TERZIARIO - Confcommercio (H011).pdf")
OUTPUT_FOLDER = Path("pdf_images")
PAGES_TO_SKIP_VISUALLY = 15   # es. per saltare indice e partire dalla pagina 16
IMAGE_RESOLUTION = 150        # 150 DPI: buona risoluzione per ispezione
# ----------------------------------------


def create_page_images(pdf_path: Path, output_dir: Path, start_page_index: int = 0, resolution: int = 150):
    """
    Apre un PDF, genera un'immagine per ogni pagina specificata e la salva.
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    print(f"Avvio estrazione immagini da '{pdf_path}'...")

    try:
        with pdfplumber.open(pdf_path) as pdf:
            total_pages = len(pdf.pages)
            pages_to_process = pdf.pages[start_page_index:]
            
            print(f"PDF contiene {total_pages} pagine. "
                  f"Elaborazione da pagina {start_page_index + 1} "
                  f"({len(pages_to_process)} pagine totali).")

            for i, page in enumerate(pages_to_process):
                page_num = page.page_number
                im = page.to_image(resolution=resolution)

                filename = f"P{page_num:04d}.png"
                output_path = output_dir / filename
                im.save(str(output_path))

                if (i + 1) % 50 == 0 or i == len(pages_to_process) - 1:
                    print(f"Salvate {i + 1} immagini. Ultima salvata: {filename}")

        print(f"\n✅ Completato. Tutte le immagini sono state salvate in '{output_dir}'.")

    except Exception as e:
        print(f"\n❌ Errore durante l'elaborazione del PDF: {e}")


def main():
    create_page_images(
        pdf_path=RULES_PATH,
        output_dir=OUTPUT_FOLDER,
        start_page_index=PAGES_TO_SKIP_VISUALLY,
        resolution=IMAGE_RESOLUTION
    )


if __name__ == "__main__":
    main()
