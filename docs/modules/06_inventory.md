# ৬. Inventory (`/desk/stock`)

## মডিউলের উদ্দেশ্য
**Inventory (Stock)** মডিউল কোম্পানির সব পণ্য, কাঁচামাল, ওয়্যারহাউস/গোডাউন, স্টক আসা-যাওয়া, সিরিয়াল/ব্যাচ নম্বর এবং স্টকের আর্থিক মূল্য (Inventory Valuation) পরিচালনা করে।

---

## মূল DocTypes ও ফিচার
- **Item & Item Group:** পণ্যের মাস্টার প্রোফাইল (Maintain Stock, UOM, Valuation Method, Reorder Level)।
- **Warehouse:** গোডাউন/স্টোর লোকেশন (Tree structure)।
- **Stock Entry:** অভ্যন্তরীণ স্টক মুভমেন্ট (`Material Receipt`, `Material Issue`, `Material Transfer`, `Manufacture`)।
- **Stock Reconciliation:** ওপেনিং স্টক বা ফিজিক্যাল অডিট অ্যাডজাস্টমেন্ট।
- **Serial No & Batch:** ওয়ারেন্টি ও মেয়াদোত্তীর্ণ পণ্য ট্র্যাকিং।
- **Reports:** `Stock Balance`, `Stock Ledger`, `Stock Projected Qty`, `Stock Ageing`।

---

## বিস্তারিত Working Process

### ধাপ ১: Item ও Warehouse সেটআপ
- প্রতিটি ভৌত পণ্যে `Maintain Stock = 1` থাকে (সার্ভিস আইটেমে `0` থাকে)।
- **Valuation Method:** `FIFO` (আগে কেনা মাল আগে বিক্রি) বা `Moving Average` অনুযায়ী সিস্টেম স্বয়ংক্রিয়ভাবে পণ্যের ইউনিট কস্ট হিসাব করে।

### ধাপ ২: স্টক ইন (Stock In)
- **Purchase Receipt** (Purchase মডিউল থেকে) অথবা **Stock Entry (`Material Receipt`)** সাবমিট করলে নির্দিষ্ট `Target Warehouse`-এ স্টক বাড়ে এবং Accounting-এ স্টক অ্যাসেট ভ্যালু বাড়ে।

### ধাপ ৩: গুদাম ট্রান্সফার ও ইস্যু (Transfer & Issue)
- **Material Transfer:** এক ওয়্যারহাউস (যেমন Main Store) থেকে আরেক ওয়্যারহাউসে (যেমন Project Site / Branch) মাল পাঠাতে ব্যবহৃত হয়।
- **Material Issue:** অভ্যন্তরীণ ব্যবহার বা নষ্ট (Damage/Consumption) হলে স্টক থেকে বাদ দেওয়ার জন্য ব্যবহৃত হয়।

### ধাপ ৪: স্টক আউট (Stock Out)
- **Delivery Note** (Sales মডিউল থেকে) সাবমিট করলে `Source Warehouse` থেকে স্টক কমে যায় এবং বিক্রীত পণ্যের কস্ট (`COGS`) Accounting-এ পোস্ট হয়।

### ধাপ ৫: Auto Reorder ও Audit
- কোনো পণ্যের **Projected Qty** যদি `Reorder Level`-এর নিচে নামে, সিস্টেম অটোমেটিক `Material Request` তৈরি করতে পারে।
- মাস/বছর শেষে **Stock Reconciliation** দিয়ে গোডাউনের আসল গণনার সাথে ERP-র স্টক মেলানো হয়।

---

## কীভাবে টেস্ট করবেন
1. **Stock Balance** রিপোর্ট ওপেন করে বর্তমান স্টক ও ভ্যালু দেখুন।
2. একটি **Stock Entry (`Material Transfer`)** তৈরি ও সাবমিট করে **Stock Ledger** রিপোর্টে ইন/আউট এন্ট্রি চেক করুন।
3. **Stock Ageing** রিপোর্ট দেখুন।
