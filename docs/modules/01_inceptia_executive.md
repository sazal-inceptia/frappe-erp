# ১. Inceptia Executive (`/desk/inceptia-executive`)

## মডিউলের উদ্দেশ্য
**Inceptia Executive** হলো কোম্পানির মালিক, MD, CEO এবং টপ ম্যানেজমেন্টের জন্য তৈরি একটি কেন্দ্রীয় **Executive BI ও Control Center**। আলাদা আলাদা মডিউলে না ঢুকেও এখান থেকে এক নজরে কোম্পানির আয়, ব্যয়, ক্রয়, প্রজেক্ট কাজের চাপ, কর্মী সংখ্যা এবং লোনের অবস্থা দেখা যায়।

---

## মূল ফিচার ও উপাদান
1. **Executive Dashboard (`Inceptia Executive`):**
   - **Number Cards:** `Inceptia Total Sales`, `Inceptia Total Purchases`, `Inceptia Operational Expenses`, `Inceptia Open Tasks`, `Inceptia Active Employees`, `Inceptia Sanctioned Loans`
   - **Charts:** `Profit and Loss`, `Sales Order Trends`, `Purchase Order Trends`
2. **Operational Expense Entry:** অফিসের দৈনন্দিন অপারেশনাল খরচ (ভাড়া, ইউটিলিটি, আপ্যায়ন, ট্রান্সপোর্ট ইত্যাদি) অনুমোদনসহ রেকর্ড করার কাস্টম DocType।
3. **Executive Reports:** `Bank Book`, `Cash Book`, `Team Productivity`, `Project Resource Allocation`, `Employee Document Expiry`।

---

## বিস্তারিত Working Process

### ক. লাইভ BI ড্যাশবোর্ড যেভাবে কাজ করে
1. প্রতিটি Number Card ও Chart সরাসরি ERP-এর লাইভ ডাটাবেসের সাথে যুক্ত (`docstatus = 1` অর্থাৎ সাবমিটেড ডকুমেন্ট)।
2. যখনই কোনো **Sales Invoice**, **Purchase Invoice**, **Operational Expense Entry**, বা **Loan** সাবমিট হয়, অথবা কোনো **Task** / **Employee** আপডেট হয়, Executive Dashboard-এর সংখ্যা অটোমেটিক আপডেট হয়ে যায়।
3. **Inceptia Total Sales** কাস্টম API (`inceptia_erp.api.get_total_sales`) দিয়ে মোট বিক্রয় হিসাব করে।

### খ. Operational Expense Entry প্রসেস (Approval সহ)
1. **তৈরি (Draft):** Accounts User নির্দিষ্ট `Operational Expense Category`, পেমেন্ট অ্যাকাউন্ট (`paid_from` / `paid_to`), তারিখ ও পরিমাণ দিয়ে এন্ট্রি তৈরি করে।
2. **অনুমোদনের জন্য প্রেরণ:** **Actions → Submit for Approval** দিলে স্ট্যাটাস `Pending Approval` হয় এবং `Accounts Manager`-এর কাছে **System Notification** যায়।
3. **অনুমোদন ও সাবমিট:** `Accounts Manager` যাচাই করে **Approve** করলে ডকুমেন্টটি সাবমিট (`docstatus = 1`) হয়; **Reject** করলে `Rejected` হয় এবং ইউজার **Revise** করে আবার পাঠাতে পারে।
4. **প্রিন্ট:** অনুমোদিত খরচের বিপরীতে `Inceptia Expense Voucher` প্রিন্ট নেওয়া যায়।

### গ. Bank Book ও Cash Book প্রসেস
1. রিপোর্ট ওপেন করে কোম্পানি, নির্দিষ্ট ব্যাংক/ক্যাশ অ্যাকাউন্ট এবং তারিখ (From Date – To Date) নির্বাচন করতে হয়।
2. সিস্টেম ওই অ্যাকাউন্টের **Opening Balance**, তারিখের মধ্যকার প্রতিটি রিসিভ ও পেমেন্ট (GL Entry থেকে), এবং **Closing Balance** হিসাব করে দেখায়।

---

## অন্যান্য মডিউলের সাথে সংযোগ
- **Accounting:** `Sales Invoice`, `Purchase Invoice`, `Bank Book`, `Cash Book` থেকে ডেটা আসে।
- **Projects:** `Open Tasks`, `Team Productivity`, `Project Resource Allocation` প্রজেক্ট ও টাইমশিট থেকে আসে।
- **HR & Payroll / Lending:** Active Employees এবং Sanctioned Loans ডেটা আসে।

---

## কীভাবে টেস্ট করবেন
1. `/desk/inceptia-executive` ওপেন করে সব Number Card এবং ৩টি Chart-এ ডেটা লোড হচ্ছে কিনা দেখুন।
2. **Bank Book** ও **Cash Book** রিপোর্ট রান করে লেজার ব্যালেন্স যাচাই করুন।
3. একটি **Operational Expense Entry** তৈরি করে `Draft → Pending Approval → Approved` ওয়ার্কফ্লো এবং `Inceptia Expense Voucher` প্রিন্ট দেখুন।
