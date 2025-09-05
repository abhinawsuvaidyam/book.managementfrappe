# Copyright (c) 2025, Abhinaw and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.model.docstatus import DocStatus


class LibraryTransaction(Document):
	def before_submit(self):
		if self.type== "issue":
			self.validate_issue()
			self.validate_maximum_limit()
			article=frappe.get_doc("Article",self.article)
			article.status="Issued"
			article.save()

		elif self.type=="Return":
			self.validate_return()
			article= frappe.get_doc("Article",self.article)
			article.status="Available"
			article.save()

	def validate_issue(self):
		self.validate_membership()
		artical=frappe.get_doc("Article",self.article)
		if artical.status=="Issued":
			frappe.throw("Article is already issued by another member")

	def validate_return(self):
		article=frappe.get_doc("Article",self.article)
		if article.status=="Available":
			frappe.throw("Article cannot be returned without being issued first")

	def validate_maximum_limit(self):
		max_articles =frappe.db.get_single_values("Library Setting","max_article")
		count=frappe.db.count(
			"Library Transaction",
			{
				"library_member":self.library_member,
				"type":"Issued",
				"docstatus":DocStatus.submitted(),

			},
		)
		if count>=max_articles:
			frappe.throw("Maximum limit reached for issuing articles")

	def validate_membership(self):
		validate_membership=frappe.db.exists(
			"Library Membership",
			{
				"library_member":self.library_member,
				"docstatus":DocStatus.submitted(),
				"from_date":("<",self.date),
				"to_date":(">",self.date),
			},

		)
		if not validate_membership:
			frappe.throw("The member does not have valid membership")

