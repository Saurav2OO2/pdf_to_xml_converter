import fitz
import camelot
from lxml import etree

input_pdf = (r"C:\Users\saurav\Desktop\PDF_TO_XML\DOC\Sample_doc_pdf_to_xml.pdf")
output_xml = "output.xml"

doc = fitz.open(input_pdf)

root = etree.Element("Document", file=input_pdf)

for page_num in range(len(doc)):
    page_node = etree.SubElement(root, "Page", number=str(page_num + 1))
    
    # ---- Extract text with style ----
    page = doc[page_num]
    blocks = page.get_text("dict")["blocks"]

    for b in blocks:
        for line in b.get("lines", []):
            for span in line.get("spans", []):
                text = span["text"].strip()
                if not text:
                    continue
                bold = "bold" in span["font"].lower()
                italic = ("italic" in span["font"].lower() 
                          or "oblique" in span["font"].lower())
                size = span["size"]

                text_node = etree.SubElement(
                    page_node, 
                    "Text",
                    bold=str(bold).lower(),
                    italic=str(italic).lower(),
                    size=str(size)
                )
                text_node.text = text

    # ---- Extract tables ----
    try:
        tables = camelot.read_pdf(input_pdf, pages=str(page_num + 1))
        
        for table in tables:
            tbl_node = etree.SubElement(page_node, "Table")
            
            df = table.df
            
            for _, row in df.iterrows():
                row_node = etree.SubElement(tbl_node, "Row")
                for cell in row:
                    cell_node = etree.SubElement(row_node, "Cell")
                    cell_node.text = str(cell)
    
    except Exception:
        # skip if no tables in page
        pass

# ---- Write to XML file ----
tree = etree.ElementTree(root)
tree.write(output_xml, pretty_print=True, xml_declaration=True, encoding="utf-8")

print(f"XML generated: {output_xml}")