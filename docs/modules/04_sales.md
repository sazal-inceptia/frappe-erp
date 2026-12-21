# ৪. Sales (`/desk/selling`)

## মডিউলের উদ্দেশ্য
**Sales** মডিউল কাস্টমারকে দরপত্র/কোটেশন দেওয়া থেকে শুরু করে অর্ডার গ্রহণ, পণ্য ডেলিভারি এবং চূড়ান্ত বিলিং (**Order-to-Cash**) পর্যন্ত পুরো প্রক্রিয়া পরিচালনা করে।

---

## মূল DocTypes ও ফিচার
- **Customer & Customer Group:** কাস্টমারের ঠিকানা, ট্যাক্স আইডি, ক্রেডিট লিমিট ও পেমেন্ট টার্মস।
- **Item Price & Pricing Rule:** বিক্রয় মূল্য, ডিসকাউন্ট ও প্রাইস লিস্ট।
- **Quotation:** কাস্টমারের জন্য অফিশিয়াল প্রাইস অফার (`Inceptia Quotation` প্রিন্ট)।
- **Sales Order (SO):** কনফার্মড অর্ডার।
- **Delivery Note (DN):** পণ্য ডেলিভারি চালান।
- **Sales Invoice (SI):** ফাইনাল ট্যাক্স ইনভয়েস (`Inceptia Tax Invoice` প্রিন্ট)।

---

## বিস্তারিত Working Process (Order-to-Cash)

### ধাপ ১: Quotation
1. CRM Opportunity, Tender, অথবা সরাসরি **Quotation** তৈরি করে আইটেম, পরিমাণ, রেট, ভ্যাট/ট্যাক্স ও মেয়াদ (`Valid Till`) দেওয়া হয়।
2. সাবমিট করে `Inceptia Quotation` PDF কাস্টমারকে পাঠানো হয়।

### ধাপ ২: Sales Order
1. কাস্টমার কোটেশন গ্রহণ করলে Quotation থেকে **Create → Sales Order** তৈরি হয় (ডেলিভারি তারিখ ও কাস্টমার PO নম্বরসহ)।
2. Sales Order সাবমিট করলে সিস্টেমে ওই পণ্যের **Reserved Qty** দেখা যায়, যাতে অন্য অর্ডারে স্টক শর্ট না পড়ে।

### ধাপ ৩: Delivery Note (Inventory-তে প্রভাব)
1. Sales Order থেকে **Create → Delivery Note** তৈরি করে গুদাম থেকে মাল বের করা হয়।
2. Delivery Note সাবমিট করলে **Inventory থেকে স্টক কমে যায়** এবং Perpetual Inventory চালু থাকলে Accounting-এ **COGS (Debit) / Stock (Credit)** পোস্ট হয়।

### ধাপ ৪: Sales Invoice (Accounting-এ প্রভাব)
1. Delivery Note বা Sales Order থেকে **Create → Sales Invoice** তৈরি করা হয়।
2. Sales Invoice সাবমিট করলে **Customer Receivable (Debit)**, **Sales Income (Credit)**, এবং **Output VAT (Credit)** পোস্ট হয়।
3. **Update Stock** টিক দিলে Delivery Note ছাড়াই সরাসরি Invoice থেকেই স্টক কমানো যায়।

### ধাপ ৫: Return ও Payment
- পণ্য ফেরত এলে `Delivery Note` / `Sales Invoice` থেকে **Create → Sales Return / Credit Note** তৈরি হয়।
- টাকা রিসিভ করলে **Create → Payment** দিয়ে `Payment Entry` হয়।

---

## প্রিন্ট ফরম্যাট ও রিপোর্ট
- **Print Formats:** `Inceptia Quotation`, `Inceptia Tax Invoice`
- **Reports:** `Sales Order Trends`, `Sales Analytics`, `Item-wise Sales History`, `Delivered Items To Be Billed`

---

## কীভাবে টেস্ট করবেন
1. একটি **Quotation** বানিয়ে সাবমিট করুন ও `Inceptia Quotation` প্রিন্ট দেখুন।
2. Quotation → **Sales Order** → **Delivery Note** → **Sales Invoice** পর্যন্ত পুরো চেইন তৈরি করে স্টক ও অ্যাকাউন্টিং লেজার দেখুন।
