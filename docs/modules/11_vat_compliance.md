# ১১. VAT Compliance (`/desk/bd-vat-compliance`)

## মডিউলের উদ্দেশ্য
**VAT Compliance** মডিউল বাংলাদেশের ভ্যাট ও সম্পূরক শুল্ক আইন অনুযায়ী মূসক চালান তৈরি, ইনপুট-আউটপুট ভ্যাট ট্র্যাকিং এবং ভ্যাট কমপ্লায়েন্স রিপোর্টিং পরিচালনা করে।

---

## মূল ফিচার ও উপাদান
- **VAT Compliance Workspace:** মূল ভ্যাট সেটআপ ও রিপোর্টিং।
- **Smart Vat Challan (Beta):** বাম পাশের ডকে আলাদা প্যানেল হিসেবে দ্রুত মূসক চালান তৈরির সুবিধা।
- **Inceptia Tax Defaults (`tax_setup.py`):** Sales ও Purchase ট্রানজ্যাকশনের জন্য ট্যাক্স ও ভ্যাট টেমপ্লেট সেটআপ।

---

## বিস্তারিত Working Process

### ধাপ ১: Tax & VAT Template Setup
- পণ্যের ধরন ও কোম্পানির রেজিস্ট্রেশন অনুযায়ী Sales Tax/VAT এবং Purchase Tax/VAT অ্যাকাউন্ট ও রেট নির্ধারিত থাকে।

### ধাপ ২: ট্রানজ্যাকশনের সাথে ভ্যাট হিসাব
1. **Sales Invoice (Output VAT):** বিক্রয়ের সময় ইনভয়েসে ভ্যাট যুক্ত হলে তা Accounting-এর Output VAT / Tax Payable লেজারে জমা হয়।
2. **Purchase Invoice (Input VAT):** কাঁচামাল বা পণ্য কেনার সময় দেওয়া ভ্যাট Input VAT হিসেবে রেকর্ড হয় (যা রিবেট/অ্যাডজাস্টমেন্টের জন্য আলাদা রাখা যায়)।

### ধাপ ৩: Smart Vat Challan ও Reporting
- **VAT Compliance** ও **Smart Vat Challan (Beta)** প্যানেল থেকে বিক্রয়/ক্রয়ের বিপরীতে মূসক চালান (যেমন Mushak-6.3) জেনারেট ও ভ্যাট সামারি যাচাই করা যায়।

---

## কীভাবে টেস্ট করবেন
1. `/desk/bd-vat-compliance` ওপেন করে বাম পাশের ডকে `VAT Compliance` ও `Smart Vat Challan (Beta)` প্যানেল দুটি চেক করুন।
2. একটি Sales/Purchase Invoice-এ VAT Template যুক্ত করে ট্যাক্স হিসাব যাচাই করুন।
