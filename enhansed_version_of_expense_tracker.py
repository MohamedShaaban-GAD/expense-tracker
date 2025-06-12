"""
This is an expense tracker program.
It allows the user to add, delete, and show their expenses.
All expenses are saved automatically to a file, with smart handling of file paths and delimiters.
"""

from datetime import datetime
import csv
import pathlib
import os
import pandas as pd
import tkinter as tk

# -- Path Setup --
current_path = pathlib.Path(__file__).parent  / "expenses_tracker.csv"

# -- Error Printing Helper --
def print_error(message, e=None):
    print(f"❌ {message}")
    if e:
        print(f"Details: {e}")

def csv_reader(file_path):
      try :
          return  pd.read_csv(file_path)
      except FileNotFoundError :
          print("❌File Not Found! ")

# -- Add New Categories Function --
def add_new_categories():
    try:
        expenses = []
        total_price = []
           
        # numberof added elements
        number = int(input("how many items will you add? "))
           
        # for loop
        for n in range (number) :
            # Input the category's name
            category = input(f"choose the category (1.Food/ 2.Drinks/ 3.Rent/ 4.Other)]: ").capitalize().strip()
            # input an item
            item = str(input(f"enter the item{n + 1}.")).capitalize().strip()
            # Input the amount
            amount = int(input("enter the amount: ").strip())
            # Input the expense
            expense = float(input("enter the expense: ").strip())
            # date and time of the process
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            if category in ['Food', 'Drinks', 'Rent', 'Other']:
                # appending elements to the lists
                expenses.append({
                                     "category": category,
                                     "item" : item,
                                     "quantity": amount,
                                     "price": expense,
                                     "total": expense * amount,
                                     "timestamp": now
                                 })   
                total_price.append(expense * amount)

            else :
                print ("❌ Invalid category! Please choose from the listed options. ")
            

        print("\nHere is your final expenses list") # Display the summary
        for cat in expenses:
            print (f'{cat["timestamp"]} | {cat["category"]} | Itm: {cat["item"]} | Qty: {cat["quantity"]} | Price: {cat["price"]:.2f} EGP | Total: {cat["total"]:.2f} EGP.')
           
        file_exists = current_path.exists()

        df = csv_reader(current_path)   
        if not file_exists :
            df = pd.DataFrame(columns=["timestamp", "category", "item", "quantity", "price", "total"])
              
        
        for new_row in expenses:
            df = pd.concat([df, pd.DataFrame([new_row])], ignore_index= True)

        df.to_csv(current_path, index=False)

        print(f"\n✅ Total expenses: {sum(total_price):.2f} EGP")

    except Exception as e:
        print_error("Error occurred during adding.", e)

# -- Delete Item Function --
def delete_item():
    try:
        item_to_remove = input("Enter the item to be removed: ").strip().capitalize()

        if not current_path.exists():
            print("❌ Expense file not found!")
            return

        df = csv_reader(current_path)
        if df is None or df.empty:
            print("The file is empty.")
            return

        if item_to_remove in df["item"].values:
            df = df[df["item"] != item_to_remove]
            df.to_csv(current_path, index=False)
        else:
            print(f"item '{item_to_remove}' not found.")
            return

        print(f"✅ item '{item_to_remove}' deleted successfully.")

    except Exception as e:
        print_error("Error occurred during deleting.", e)

# -- Show Expenses Function --
def show_expenses():
    try:
        if not current_path.exists():
            print("No expenses file found.")
            return

        df = csv_reader(current_path)
        if df is None or df.empty:
            print("📂 The file exists but no expense data found.")
            return

        print("\n{:<15} {:<10} {:<10} {:<10}".format("Category", "item", "Quantity", "Price", "Total"))
        print("-" * 50)
        for index, row in df.iterrows():
             print("{:<15} {:<10} {:<10.2f} {:<10.2f}".format(
                 row["category"],
                 row["item"],
                 row["quantity"],
                 row["price"],
                 row["total"]
             ))

        # عرض الإجمالي النهائي
        df["total"] = df["total"].astype(float)
        total = sum((df["total"]) )
        print(f"\n💰 Total Expenses: {total:.2f} EGP")

    except Exception as e:
        print_error("Error occurred during showing expenses.", e)

# -- total by category function --
def total_by_category():
    try :
        file_path = current_path
        if not file_path.exists():
            print("❌ Expense file not found!")
            return
        
        df = pd.read_csv(file_path)
        if df is None or df.empty:
            print ("The file exists but it's empty! ")
            return

        option = str(input("would you like to see all categories' total expenses or just one category(enter (all/one))")).strip().capitalize()

        if option == "All":
            total = df.groupby("category")["total"].sum()
            print(f"\nTotal expenses by category:\n{total}")
            print("\n" + "-" * 40)

        elif option == "One":
            cat = str(input("Enter a category. ")).strip().capitalize()
            if cat in df["category"].values :
               print (f"Total expenses for {cat} is: {(df[df['category'] == cat])['total'].sum():.2f} EGP")
               print("\n" + "-" * 40)
            else :
                print(f"Category: {cat} NOT found! ")
                return

    except Exception as e:
        print_error("❌An error ocurred during showing total expenses by category!", e)

# -- Total By Date Function --
def total_by_date():
    try:
        if not current_path.exists():
            print("❌ Expense file not found!")
            return

        df = csv_reader(current_path)
        if df is None or df.empty:
            print("📂 The file exists but it's empty.")
            return

        # convert timestamp to datetime
        df["timestamp"] = pd.to_datetime(df["timestamp"], format="%Y-%m-%d %H : %M : %S")

        option = input("Choose date filter: day / month / year: ").strip().capitalize()

        if option == "Day":
            day = input("Enter the day (YYYY-MM-DD): ").strip()
            day = pd.to_datetime(day)
            filtered = df[df["timestamp"].dt.date == day.date()]

        elif option == "Month":
            month = int(input("Enter the month (1-12): ").strip())
            year = int(input("Enter the year (e.g. 2024): ").strip())
            filtered = df[(df["timestamp"].dt.month == month) & (df["timestamp"].dt.year == year)]

        elif option == "Year":
            year = int(input("Enter the year (e.g. 2024): ").strip())
            filtered = df[df["timestamp"].dt.year == year]

        else:
            print("❌ Invalid option!")
            return

        if filtered.empty:
            print("No expenses found for the selected date.")
        else:
            total = filtered["total"].sum()
            print(f"\n💰 Total expenses for selected {option}: {total:.2f} EGP")

    except Exception as e:
        print_error("Error occurred during filtering by date.", e)


# -- Main Control Loop --
def main():
    while True:
        option = ""
        try:
            option = input("Would you like to (1.add/2.delete/3.show/4.specific category total/0.exit) expenses?(choose the number of process). ").strip()

            if option == "1":
                name = "Add Item"
                add_new_categories()
            elif option == "2":
                name = "Delete Item"
                delete_item()
            elif option == "3":
                name = "Show expenses"
                show_expenses()
            elif option == "4":
                name = "Total by category"
                total_by_category()
            elif option == "5":
                name = "Total by date"
                total_by_date()
            elif option == "0":
                name = "Exit program"
                break
            else:
                raise ValueError

        except ValueError:
            print("Please enter a valid option (add/delete/show/exit).")
        except Exception:
            print("An unexpected error occurred.")
        finally:
            print(f"\n>>> Done with {name.upper()} operation.\n{'-'*40}")


# def add_expense_gui():
#      root = tk.Tk()
#      root.title("Expense Tracker")
#      add_button = tk.Button(root, text= 'Add Expense', command= lambda : print('Add Expense button activated'))
#      add_button.pack()
#      category_label = tk.Label(root, text="category")
#      category_label.pack()
#      category_entry = tk.Entry(root)
#      category_entry.pack()
#      item_label = tk.Label(root, text="item")
#      item_label.pack()
#      item_entry = tk.Entry(root)
#      item_entry.pack()
#      quantity_label = tk.Label(root, text="quantity")
#      quantity_label.pack()
#      quantity_entry = tk.Entry(root)
#      quantity_entry.pack()
#      price_label = tk.Label(root, text="price")
#      price_label.pack()
#      price_entry = tk.Entry(root)
#      price_entry.pack()
#      root.mainloop()
#      from datetime import datetime
#      def save_expense():
#         category = category_entry.get().strip().capitalize()
#         item = item_entry.get().strip().capitalize()
#         quantity = int(quantity_entry.get().strip())
#         price = float(price_entry.get().strip())
#         total = quantity * price
#         now = datetime.now().strftime("%Y-%m-%d %H : %M : %S")

     

if __name__ == "__main__":
    main()