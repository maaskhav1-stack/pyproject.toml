import toga
from toga.style import Pack
from toga.style.pack import COLUMN, ROW
import json
import os
import csv
from datetime import datetime
from pathlib import Path

class ExpenseManager(toga.App):
    def startup(self):
        # تعیین مسیر ذخیره‌سازی امن برای موبایل و دسکتاپ
        self.app_support_dir = Path(self.paths.app_support_dir)
        self.app_support_dir.mkdir(parents=True, exist_ok=True)
        
        self.expenses_file = self.app_support_dir / "expenses_data.json"
        self.centers_file = self.app_support_dir / "expense_centers.json"

        self.expenses = self.load_json(self.expenses_file, [])
        self.centers = self.load_json(self.centers_file, ["سایر"])

        # UI Elements
        self.main_box = toga.Box(style=Pack(direction=COLUMN, padding=10))
        
        # Header
        self.title_label = toga.Label("مدیریت هزینه‌ها", style=Pack(padding=10, font_size=20))
        self.main_box.add(self.title_label)

        # Inputs
        self.center_select = toga.Selection(items=self.centers, style=Pack(padding=5))
        self.main_box.add(toga.Label("مرکز هزینه:", style=Pack(padding=5)))
        self.main_box.add(self.center_select)

        self.title_input = toga.TextInput(placeholder="عنوان هزینه", style=Pack(padding=5))
        self.main_box.add(toga.Label("عنوان:", style=Pack(padding=5)))
        self.main_box.add(self.title_input)

        self.amount_input = toga.TextInput(placeholder="مبلغ (عدد)", style=Pack(padding=5))
        self.main_box.add(toga.Label("مبلغ:", style=Pack(padding=5)))
        self.main_box.add(self.amount_input)

        self.date_input = toga.TextInput(placeholder="تاریخ (YYYY-MM-DD)", style=Pack(padding=5))
        self.date_input.value = datetime.now().strftime("%Y-%m-%d")
        self.main_box.add(toga.Label("تاریخ:", style=Pack(padding=5)))
        self.main_box.add(self.date_input)

        # Buttons
        btn_box = toga.Box(style=Pack(direction=ROW, padding=5))
        add_btn = toga.Button("افزودن", on_press=self.add_expense, style=Pack(flex=1, padding=5))
        del_btn = toga.Button("حذف انتخاب شده", on_press=self.delete_expense, style=Pack(flex=1, padding=5))
        btn_box.add(add_btn)
        btn_box.add(del_btn)
        self.main_box.add(btn_box)

        # Table
        self.table = toga.Table(
            headings=['تاریخ', 'مرکز', 'عنوان', 'مبلغ'],
            style=Pack(flex=1, padding=5)
        )
        self.main_box.add(self.table)
        self.refresh_table()

        # Total
        self.total_label = toga.Label("جمع کل: 0", style=Pack(padding=10, font_size=15))
        self.main_box.add(self.total_label)

        # Report Button
        report_btn = toga.Button("خروجی CSV", on_press=self.export_csv, style=Pack(padding=10))
        self.main_box.add(report_btn)

        self.main_window = toga.Window(title=self.name, style=Pack(flex=1))
        self.main_window.content = self.main_box
        self.main_window.show()

    def load_json(self, file_path, default):
        if file_path.exists():
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return default

    def save_data(self):
        with open(self.expenses_file, 'w', encoding='utf-8') as f:
            json.dump(self.expenses, f, ensure_ascii=False, indent=4)
        with open(self.centers_file, 'w', encoding='utf-8') as f:
            json.dump(self.centers, f, ensure_ascii=False, indent=4)

    def add_expense(self, widget):
        try:
            amount = int(self.amount_input.value)
            new_entry = {
                "date": self.date_input.value,
                "center": self.center_select.value,
                "title": self.title_input.value,
                "amount": amount
            }
            self.expenses.append(new_entry)
            self.save_data()
            self.refresh_table()
            # Clear inputs
            self.title_input.value = ""
            self.amount_input.value = ""
        except ValueError:
            self.main_window.info_dialog("خطا", "لطفاً مبلغ را به صورت عدد وارد کنید.")

    def delete_expense(self, widget):
        selection = self.table.selection
        if selection:
            # در Toga برای حذف بر اساس ایندکس جدول
            idx = self.table.selection_index
            del self.expenses[idx]
            self.save_data()
            self.refresh_table()

    def refresh_table(self):
        self.table.data = []
        total = 0
        for e in self.expenses:
            self.table.data.append((e['date'], e['center'], e['title'], str(e['amount'])))
            total += e['amount']
        self.total_label.text = f"جمع کل: {total}"

    def export_csv(self, widget):
        export_path = self.app_support_dir / "report.csv"
        with open(export_path, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.writer(f)
            writer.writerow(['تاریخ', 'مرکز', 'عنوان', 'مبلغ'])
            for e in self.expenses:
                writer.writerow([e['date'], e['center'], e['title'], e['amount']])
        self.main_window.info_dialog("موفقیت", f"فایل در این مسیر ذخیره شد:\n{export_path}")

def main(app):
    return ExpenseManager(app, name="مدیریت هزینه")

if __name__ == "__main__":
    from toga import App
    app = main(App("com.chochak.expense", "Chochak Expense"))
    app.main_loop()
