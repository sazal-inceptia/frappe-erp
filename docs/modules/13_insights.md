# ১৩. Insights (`/insights`)

## মডিউলের উদ্দেশ্য
**Insights** হলো একটি নো-কোড **Business Intelligence (BI) ও Data Analytics** অ্যাপ। এটি ব্যবহার করে আপনি প্রোগ্রামিং কোড না লিখেই ERP-এর যেকোনো ডেটা থেকে কাস্টম রিপোর্ট, পিভট টেবিল এবং ইন্টারঅ্যাকটিভ চার্ট বানাতে পারেন।

---

## মূল ফিচার ও উপাদান
- **Data Sources:** ERP-এর লাইভ ডাটাবেস টেবিলের সাথে সরাসরি সংযোগ।
- **Workbooks & Visual Query Builder:** কোড ছাড়াই টেবিল Join, Filter, Group By, ও Calculated Column তৈরি।
- **Charts & Dashboards:** Bar, Line, Pie, Number Card, Pivot Table তৈরি ও শেয়ারিং।

---

## বিস্তারিত Working Process

### ধাপ ১: Data Source নির্বাচন
- `Insights` স্বয়ংক্রিয়ভাবে সাইটের ডাটাবেস (`Frappe/ERPNext`) থেকে সব টেবিল (`tabSales Invoice`, `tabTender`, `tabEmployee`, ইত্যাদি) পড়তে পারে।

### ধাপ ২: Query / Transformation তৈরি
1. একটি নতুন **Workbook** খুলে এক বা একাধিক টেবিল সিলেক্ট করা হয়।
2. Visual builder দিয়ে প্রয়োজনীয় কলাম নেওয়া, তারিখ বা স্ট্যাটাস অনুযায়ী **Filter** করা, এবং **Sum / Count / Average** দিয়ে **Summarize** করা যায়।

### ধাপ ৩: Visualization & Dashboard
1. তৈরি করা ডেটা সেট থেকে সাথে সাথে চার্ট (Bar, Line, Donut, Pivot) বানানো যায়।
2. একাধিক চার্ট একসাথে সাজিয়ে কাস্টম **Dashboard** বানিয়ে ম্যানেজমেন্টের সাথে শেয়ার করা যায়।

---

## কীভাবে টেস্ট করবেন
1. `/insights` ওপেন করে বিদ্যমান Workbook / Dashboard দেখুন।
2. একটি নতুন Workbook-এ `Sales Invoice` বা `Tender` টেবিল নিয়ে একটি সিম্পল Count/Sum চার্ট তৈরি করে দেখুন।
