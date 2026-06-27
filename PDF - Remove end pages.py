import os
from pathlib import Path
from pypdf import PdfReader, PdfWriter

def batch_remove_last_two_pages_inplace(folder_path):
    input_dir = Path(folder_path)
    
    # Find all PDF files
    pdf_files = list(input_dir.glob("*.pdf")) + list(input_dir.glob("*.PDF"))
    pdf_files = list(set(pdf_files))
    
    if not pdf_files:
        print(f"No PDF files found in: {input_dir}")
        return

    print(f"Found {len(pdf_files)} PDF(s) to process inplace.\n" + "-"*40)

    for pdf_path in pdf_files:
        # Skip temporary files if a previous run crashed midway
        if pdf_path.name.startswith("~temp_"):
            continue
            
        try:
            reader = PdfReader(pdf_path)
            total_pages = len(reader.pages)
            
            # Guardrail: Ensure the document has more than 2 pages
            if total_pages <= 2:
                print(f"Skipped: '{pdf_path.name}' (Only has {total_pages} pages, cannot remove last 2).")
                continue
                
            writer = PdfWriter()
            
            # CRITICAL CHANGE HERE: Loop from the very first page up to (total - 2)
            for page_num in range(0, total_pages - 2):
                writer.add_page(reader.pages[page_num])
            
            # Define a temporary file path in the same directory
            temp_file_path = pdf_path.with_name(f"~temp_{pdf_path.name}")
            
            # Write to the temp file first
            with open(temp_file_path, "wb") as out_file:
                writer.write(out_file)
            
            # Explicitly close the reader stream by deleting the reader instance 
            # to release the file lock (critical on Windows)
            del reader 
            
            # Overwrite the original file with the temp file
            temp_file_path.replace(pdf_path)
            
            print(f"Successfully modified inplace: '{pdf_path.name}'")
            
        except Exception as e:
            print(f"Error processing '{pdf_path.name}': {e}")
            # Clean up the temp file if it was created but failed to swap
            if 'temp_file_path' in locals() and temp_file_path.exists():
                try:
                    temp_file_path.unlink()
                except:
                    pass

# --- Example Usage ---
TARGET_FOLDER = r"C:\Users\allin\Desktop\2026"
batch_remove_last_two_pages_inplace(TARGET_FOLDER)