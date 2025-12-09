#!/usr/bin/env python3
"""
PDF Page Extractor
Extracts specific pages from a PDF file and saves them to a new PDF.
"""

from pypdf import PdfReader, PdfWriter
import sys
import os


def extract_pdf_pages(input_pdf, start_page, end_page, output_pdf, page_offset=0):
    """
    Extract pages from a PDF file and save to a new PDF.

    Args:
        input_pdf (str): Path to the input PDF file
        start_page (int): Starting page number (1-indexed, or printed page number if offset is used)
        end_page (int): Ending page number (1-indexed, inclusive, or printed page number if offset is used)
        output_pdf (str): Path to the output PDF file
        page_offset (int): Offset between printed page numbers and PDF page numbers
                          (e.g., if printed page 1 is PDF page 23, offset is 22)

    Returns:
        bool: True if successful, False otherwise
    """
    try:
        # Check if input file exists
        if not os.path.exists(input_pdf):
            print(f"Error: Input file '{input_pdf}' not found!")
            return False

        # Read the input PDF
        reader = PdfReader(input_pdf)
        total_pages = len(reader.pages)

        print(f"Input PDF: {input_pdf}")
        print(f"Total pages in PDF: {total_pages}")

        # Calculate actual PDF page numbers
        pdf_start = start_page + page_offset
        pdf_end = end_page + page_offset

        if page_offset != 0:
            print(f"Page offset: {page_offset}")
            print(f"Printed pages {start_page}-{end_page} → PDF pages {pdf_start}-{pdf_end}")

        # Validate page numbers
        if pdf_start < 1 or pdf_end > total_pages:
            print(f"Error: PDF page range {pdf_start}-{pdf_end} is invalid!")
            print(f"PDF has {total_pages} pages (valid range: 1-{total_pages})")
            if page_offset != 0:
                print(f"Hint: Check your page offset. You're using offset={page_offset}")
            return False

        if pdf_start > pdf_end:
            print(f"Error: Start page cannot be greater than end page")
            return False

        # Create a PDF writer object
        writer = PdfWriter()

        # Extract pages (convert to 0-indexed for internal use)
        pages_to_extract = range(pdf_start - 1, pdf_end)

        for page_num in pages_to_extract:
            writer.add_page(reader.pages[page_num])

        # Write to output file
        with open(output_pdf, 'wb') as output_file:
            writer.write(output_file)

        pages_extracted = end_page - start_page + 1
        if page_offset != 0:
            print(f"\n✓ Successfully extracted printed pages {start_page} to {end_page}")
            print(f"✓ (PDF pages {pdf_start} to {pdf_end})")
        else:
            print(f"\n✓ Successfully extracted pages {start_page} to {end_page}")
        print(f"✓ {pages_extracted} page(s) saved to: {output_pdf}")

        return True

    except Exception as e:
        print(f"Error: {str(e)}")
        return False


def main():
    """
    Main function to handle command-line arguments and execute extraction.
    """
    # Example usage
    print("=" * 60)
    print("PDF Page Extractor")
    print("=" * 60)

    # Check command-line arguments
    if len(sys.argv) >= 5:
        # Command-line mode
        input_pdf = sys.argv[1]
        start_page = int(sys.argv[2])
        end_page = int(sys.argv[3])
        output_pdf = sys.argv[4]
        page_offset = int(sys.argv[5]) if len(sys.argv) == 6 else 0
    else:
        # Interactive mode
        print("\nUsage: python extract_pdf_pages.py <input.pdf> <start_page> <end_page> <output.pdf> [offset]")
        print("\nExample: python extract_pdf_pages.py book.pdf 312 330 output.pdf 22")
        print("         (extracts printed pages 312-330, which are PDF pages 334-352)")
        print("\nInteractive Mode:")
        print("-" * 60)

        input_pdf = input("Enter input PDF filename: ").strip()
        start_page = int(input("Enter start page number (printed page): ").strip())
        end_page = int(input("Enter end page number (printed page): ").strip())
        output_pdf = input("Enter output PDF filename: ").strip()

        offset_input = input("Enter page offset (0 if none, or press Enter): ").strip()
        page_offset = int(offset_input) if offset_input else 0

    print("\n" + "-" * 60)

    # Extract pages
    success = extract_pdf_pages(input_pdf, start_page, end_page, output_pdf, page_offset)

    print("-" * 60)

    if success:
        print("\n✓ Operation completed successfully!")
    else:
        print("\n✗ Operation failed!")
        sys.exit(1)


if __name__ == "__main__":
    main()
