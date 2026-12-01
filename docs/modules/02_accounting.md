# ২. Accounting (`/desk/accounting`)

## মডিউলের উদ্দেশ্য
**Accounting** হলো পুরো ERP-এর আর্থিক মেরুদণ্ড। কোম্পানির প্রতিটি ক্রয়, বিক্রয়, পেমেন্ট, বেতন, লোন এবং অফিস খরচের হিসাব ডাবল-এন্ট্রি (Debit = Credit) নিয়মে এখানে সংরক্ষিত হয়।

---

## মূল DocTypes ও ফিচার
- **Chart of Accounts (COA):** Asset, Liability, Income, Expense, Equity-র ট্রি স্ট্রাকচার।
- **Sales Invoice & Purchase Invoice:** কাস্টমার ও সাপ্লায়ার বিলিং।
- **Payment Entry:** ব্যাংক/ক্যাশ রিসিভ, পেমেন্ট এবং ইন্টার-ব্যাংক ট্রান্সফার।
- **Journal Entry:** ম্যানুয়াল অ্যাডজাস্টমেন্ট, ওপেনিং ব্যালেন্স, বা সমন্বয় এন্ট্রি।
- **Fixed Assets:** সম্পত্তি ক্রয়, ক্যাপিটালাইজেশন ও অটো ডেপ্রিসিয়েশন।
- **Reports:** General Ledger, Trial Balance, Profit and Loss Statement, Balance Sheet, Accounts Receivable / Payable।

---

## বিস্তারিত Working Process

### ধাপ ১: Chart of Accounts ও Fiscal Year
- কোম্পানির সব লেজার অ্যাকাউন্ট ৫টি প্রধান গ্রুপে ভাগ করা থাকে: **Application of Funds (Assets)**, **Sources of Funds (Liabilities)**, **Income**, **Expenses**, এবং **Equity**।
- প্রতিটি ব্যাংকের জন্য আলাদা Bank Account এবং হাতে থাকা টাকার জন্য Cash Account থাকে।

### ধাপ ২: অন্যান্য মডিউল থেকে অটো GL Posting
ERP-তে আপনাকে আলাদা করে জার্নাল লিখতে হয় না; ট্রানজ্যাকশন সাবমিট করলেই Accounting-এ অটো এন্ট্রি পড়ে:
- **Sales Invoice সাবমিট:** `Debtors/Customer (Debit)` ↔ `Sales Income + VAT (Credit)`।
- **Purchase Invoice সাবমিট:** `Expense / Stock Received But Not Billed (Debit)` ↔ `Creditors/Supplier (Credit)`।
- **Delivery Note (Perpetual Inventory):** `Cost of Goods Sold (Debit)` ↔ `Stock In Hand (Credit)`।
- **Purchase Receipt (Perpetual Inventory):** `Stock In Hand (Debit)` ↔ `Stock Received But Not Billed (Credit)`।

### ধাপ ৩: Payment Entry ও Invoice Reconciliation
1. কাস্টমার টাকা দিলে `Payment Entry (Receive)` তৈরি করে নির্দিষ্ট `Sales Invoice`-এর সাথে লিংক করা হয়।
2. সাপ্লায়ারকে টাকা দিলে `Payment Entry (Pay)` তৈরি করে `Purchase Invoice`-এর সাথে লিংক করা হয়।
3. সাবমিট করলে ইনভয়েসের `Outstanding Amount` কমে ০ হয়ে যায় এবং স্ট্যাটাস **Paid** হয়।

### ধাপ ৪: Fixed Assets (সম্পত্তি ব্যবস্থাপনা)
- অফিসের ল্যাপটপ, মেশিনারি বা গাড়ি কিনলে `Asset` তৈরি করে Depreciation Schedule দিলে সিস্টেম প্রতি মাসে/বছরে অটো ডেপ্রিসিয়েশন `Journal Entry` করে।

### ধাপ ৫: Financial Closing ও রিপোর্টিং
- যেকোনো সময়ে **General Ledger** (প্রতিটি অ্যাকাউন্টের বিস্তারিত), **Trial Balance** (সব অ্যাকাউন্টের ডেবিট-ক্রেডিট ব্যালেন্স), **Profit & Loss** (লাভ-ক্ষতি), এবং **Balance Sheet** (সম্পদ ও দায়) দেখা যায়।

---

## প্রিন্ট ফরম্যাট
- `Inceptia Tax Invoice` (Sales Invoice-এর ডিফল্ট প্রিন্ট ফরম্যাট)

---

## কীভাবে টেস্ট করবেন
1. **Chart of Accounts** খুলে Asset/Liability/Income/Expense ট্রি দেখুন।
2. একটি সাবমিটেড **Sales Invoice** খুলে **View → Accounting Ledger** দেখুন এবং **Print** (`Inceptia Tax Invoice`) চেক করুন।
3. **Payment Entry** করে ইনভয়েসের Outstanding শূন্য হওয়া দেখুন।
4. **Profit and Loss Statement** ও **Balance Sheet** রান করুন।
