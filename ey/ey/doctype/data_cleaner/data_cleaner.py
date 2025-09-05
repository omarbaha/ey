# data_cleaner/data_cleaner/doctype/data_cleaner/data_cleaner.py
import io, os
import frappe
import pandas as pd
from frappe.model.document import Document
from frappe.utils.file_manager import get_file
import base64


class DataCleaner(Document):
	def on_submit(self):
		self.clean_and_overwrite()

	def clean_and_overwrite(self):
		frappe.msgprint("1111111111111111111")

		ext = os.path.splitext(self.data_file)[1].lower()
		if ext not in (".csv", ".xlsx", ".xls"):
			frappe.throw("Invalid file extension. Only [csv, xlsx, xls] allowed.")

		frappe.msgprint(f"2222222222222222 {ext}")

		# احصل على File doc
		file_row = frappe.get_all(
			"File",
			filters={"file_url": self.data_file},
			fields=["name", "is_private", "file_url", "file_name"],
			limit=1,
		)
		frappe.msgprint(f"33333333333333333333 {file_row} :::: {self.data_file}")
		if not file_row:
			frappe.throw(f"File not found for URL: {self.data_file}")
		
		file_doc = frappe.get_doc("File", file_row[0].name)

		# نحمّل البايتات
		# fname, content = get_file("/files/clean_rows.xlsx")

		frappe.msgprint("44444444444444444")
		full_path = f"/home/frappe/frappe-bench/sites/ey.wowdigital.sa/public{file_doc.file_url}"

		with open(full_path, "rb") as f:
			file_content = f.read()
		
		bio = io.BytesIO(file_content)
		
		# نقرأ DataFrame
		if ext == ".csv":
			df = pd.read_csv(bio)
		elif ext == ".xlsx":
			df = pd.read_excel(bio, engine="openpyxl", header=None)
		else:  # .xls
			try:
				df = pd.read_excel(bio, engine="xlrd", header=None)  # تأكد من تثبيت xlrd للقديمة .xls
			except Exception as e:
				frappe.throw(f"Reading .xls failed. Ensure xlrd is installed. Error: {e}")
		# frappe.throw(str(ext))

		frappe.msgprint(f"5555555555555555555555555 ::::: {df}")

		# نجهّز الأرقام (قيمة واحدة لكل من الصف والعمود)
		# r = self.end_row_index
		# c = self.number_of_columns
		for i in range(self.start_row_index-1, self.end_row_index):
			df = df.drop(index=i, errors="ignore")
		
		# for i in range(self.start_row_index-1, self.end_row_index):
		df = df.drop(columns=df.columns[self.start_column_index-1:self.end_column_index], errors="ignore")

		df.reset_index(drop=True, inplace=True)


		# نعيد الترميز بنفس الامتداد
		out = io.BytesIO()
		if ext == ".csv":
			df.to_csv(out, index=False)
		elif ext == ".xlsx":
			with pd.ExcelWriter(out, engine="openpyxl") as writer:
				df.to_excel(writer, index=False)
		else:  # ".xls" -> الكتابة كـ xlsx أكثر وثوقية
			with pd.ExcelWriter(out, engine="openpyxl") as writer:
				df.to_excel(writer, index=False)

		frappe.msgprint("77777777777777777777777")

		out.seek(0)

		# المسار الفعلي ونستبدل الملف
		base = frappe.get_site_path("private", "files") if file_doc.is_private else frappe.get_site_path("public", "files")
		filename_only = os.path.basename(file_doc.file_url)
		# full_path = os.path.join(base, filename_only)


		frappe.msgprint(f"88888888888888888888888 {full_path}")
		
		with open(full_path, "wb") as f:
			f.write(out.read())

		# تحديث حجم الملف
		try:
			file_doc.file_size = os.path.getsize(full_path)
			file_doc.save(ignore_permissions=True)
			frappe.msgprint("000000000000000000000000")

		except Exception:
			frappe.throw("mmmmmmmmmmmmmmmmm")
			pass
