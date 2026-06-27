import os
from pathlib import Path
from pypdf import PdfReader, PdfWriter

def batch_modify_and_rename_pdfs(folder_path, prefix_string):
    input_dir = Path(folder_path)
    
    # Find all PDF files
    pdf_files = list(input_dir.glob("*.pdf")) + list(input_dir.glob("*.PDF"))
    pdf_files = list(set(pdf_files))
    
    if not pdf_files:
        print(f"No PDF files found in: {input_dir}")
        return

    print(f"Found {len(pdf_files)} PDF(s) to process.\n" + "-"*40)

    for pdf_path in pdf_files:
        # Skip temporary files or files that already have the prefix to prevent double-processing
        if pdf_path.name.startswith("~temp_") or pdf_path.name.startswith(prefix_string):
            continue
            
        try:
            reader = PdfReader(pdf_path)
            total_pages = len(reader.pages)
            
            if total_pages <= 4:
                print(f"Skipped: '{pdf_path.name}' (Only has {total_pages} pages).")
                continue
                
            writer = PdfWriter()
            
            # Slice from index 4 to end
            for page_num in range(4, total_pages):
                writer.add_page(reader.pages[page_num])
            
            # Define a temporary file path in the same directory
            temp_file_path = pdf_path.with_name(f"~temp_{pdf_path.name}")
            
            # Write to the temp file first
            with open(temp_file_path, "wb") as out_file:
                writer.write(out_file)
            
            # Explicitly close the reader stream to unlock the file
            del reader 
            
            # Define the new filename with the prefix prepended
            # Example: input.pdf -> 23_input.pdf
            new_file_path = pdf_path.with_name(f"{prefix_string}{pdf_path.name}")
            
            # Move the temp file to the new filename path
            temp_file_path.replace(new_file_path)
            
            # Delete the original unmodified file since the new prefixed file exists
            pdf_path.unlink()
            
            print(f"Processed & Renamed: '{pdf_path.name}' -> '{new_file_path.name}'")
            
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
PREFIX = "26_"  # Change this to whatever you want prepended (e.g., "23 ", "23_", "REV_")

batch_modify_and_rename_pdfs(TARGET_FOLDER, PREFIX)