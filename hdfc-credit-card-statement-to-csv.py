
from pdfminer.pdfdocument import PDFPasswordIncorrect
from sys import exit
from tkinter import filedialog, simpledialog, messagebox

import csv
import pdfplumber
import tkinter


def select_input_file():
    file_path = filedialog.askopenfilename(filetypes=[("PDF files", "*.pdf *.PDF")])
    input_file_path.set(file_path)


def select_output_file():
    file_path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv *.CSV")])
    output_file_path.set(file_path)


def get_password():
    password_dialog = simpledialog.askstring("Password", "Enter the password:", show='*')
    password.set(password_dialog)


def get_currency(description, is_domestic):
    if is_domestic:
        return "INR"
    return description.split()[-2]


def get_forex_amount(description, is_domestic):
    if is_domestic:
        return ""
    return description.split()[-1]


def get_forex_rate(forex_amount, inr_amount):
    if not forex_amount:
        return ""
    rate = float(inr_amount) /  float(forex_amount)
    return round(rate, 2)


def get_credit(amount):
    credit = "0"
    if "CR" in amount.upper():
        credit = f'{amount.replace("Cr", "")}'
    return credit.replace(",", "").strip()

def get_debit(amount):
    debit = "0"
    if not "CR" in amount.upper():
        debit = f'{amount.replace("Cr", "")}'
    return debit.replace(",", "").strip()

def get_transaction(row, is_domestic):
    # The amount is in the second last column
    amount_index = len(row) - 2

    transaction = {}
    transaction["date"] = row[0].replace("null", "")
    transaction["description"] = row[1]
    transaction["currency"] = get_currency(row[1], is_domestic)
    transaction["forex_amount"] = get_forex_amount(row[1], is_domestic)
    transaction["forex_rate"] = get_forex_rate(forex_amount = get_forex_amount(row[1], is_domestic), inr_amount = row[amount_index])
    #transaction["amount"] = get_amount(row[amount_index])
    transaction["credit"] = get_credit(row[amount_index])
    transaction["debit"] = get_debit(row[amount_index])
    transaction["type"] = "Credit" if "Cr" in row[amount_index] else "Debit"

    return transaction


def convert_file():
    # Check if we have a input file
    if input_file_path.get() == '':
        messagebox.showwarning("Input Error!", "Input PDF file not set.")
        return

    # Check if we have an output file
    if output_file_path.get() == '':
        messagebox.showwarning("Input Error!", "Output CSV file not set.")
        return

    # Get the password in a string and set it to None if the string is empty
    password_string = password.get()
    if password_string == '':
        password_string = None
        print("Password not set.")

    # Open the PDF file
    try:
        pdf = pdfplumber.open(input_file_path.get(), password=password_string)
    except pdfplumber.utils.exceptions.PdfminerException as e:
        messagebox.showwarning("PDF Error!", "An error occurred while processing the PDF file, please check the input path and the PDF password.")
        return

    pages = pdf.pages

    transactions = []

    for page in pages:
        text = page.extract_text()

        if "Domestic Transactions" in text:
            print("Domestic Transactions")
            for index, row in enumerate(page.extract_table()):
                # Do nothing for the first line (header) and if the first column is empty or None
                if index == 0 or not row[0]:
                    continue
                transactions.append(get_transaction(row, is_domestic = True))

        elif "International Transactions" in text:
            print("International Transactions")
            for index, row in enumerate(page.extract_table()):
                # Do nothing for the first line (header) and if the first column is empty or None
                if index == 0 or not row[0]:
                    continue
                transactions.append(get_transaction(row, is_domestic = False))

    fields = ["date", "currency", "description", "forex_amount", "forex_rate", "credit", "debit", "type"]

    with open(output_file_path.get(), 'w') as csv_file:
        writer = csv.DictWriter(csv_file, quoting=csv.QUOTE_ALL, fieldnames=fields)
        writer.writeheader()
        for transaction in transactions:
            writer.writerow(transaction)

    messagebox.showinfo("Done!","The transactions have been wirtten in the CSV file.\nClick OK to close")
    exit()


def create_main_window():
    global input_file_path, output_file_path, password
    main_window =  tkinter.Tk()
    main_window.title("HDFC Credit Card PDF to CSV")
    # Define variables
    input_file_path = tkinter.StringVar()
    output_file_path = tkinter.StringVar()
    password = tkinter.StringVar()
    # Input file path selector
    tkinter.Label(main_window, text="Input PDF File:").pack(pady=5)
    tkinter.Entry(main_window, textvariable=input_file_path, width=50).pack(pady=5)
    tkinter.Button(main_window, text="Browse", command=select_input_file).pack(pady=5)
    # Output file path selector
    tkinter.Label(main_window, text="Output CSV File:").pack(pady=5)
    tkinter.Entry(main_window, textvariable=output_file_path, width=50).pack(pady=5)
    tkinter.Button(main_window, text="Browse", command=select_output_file).pack(pady=5)
    # Password entry button
    tkinter.Button(main_window, text="Enter Password", command=get_password).pack(pady=5)
    tkinter.Button(main_window, text="Process Files", command=convert_file).pack(pady=20)
    main_window.mainloop()


create_main_window()
exit()

