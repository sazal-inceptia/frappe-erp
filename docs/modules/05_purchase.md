# ৫. Purchase (`/desk/buying`)

## মডিউলের উদ্দেশ্য
**Purchase** মডিউল কোম্পানির প্রয়োজনীয় পণ্য, কাঁচামাল বা সার্ভিস কেনার পুরো প্রক্রিয়া (**Procure-to-Pay**) — চাহিদাপত্র থেকে শুরু করে সাপ্লায়ার পেমেন্ট পর্যন্ত নিয়ন্ত্রণ করে।

---

## মূল DocTypes ও ফিচার
- **Supplier & Supplier Group:** ভেন্ডর তথ্য, পেমেন্ট টার্মস ও ট্যাক্স আইডি।
- **Material Request (MR):** অভ্যন্তরীণ ক্রয়ের চাহিদা।
- **Request for Quotation (RFQ) & Supplier Quotation:** একাধিক সাপ্লায়ারের দর যাচাই।
- **Purchase Order (PO):** অনুমোদিত ক্রয়াদেশ (`Inceptia Purchase Order` প্রিন্ট)।
- **Purchase Receipt (PR):** গুদামে মাল গ্রহণ।
- **Purchase Invoice (PI):** সাপ্লায়ারের বিল।

---

## বিস্তারিত Working Process (Procure-to-Pay)

### ধাপ ১: Material Request
1. স্টোর, প্রজেক্ট বা সেলস টিম থেকে পণ্যের চাহিদা (`Material Request` - Type: `Purchase`) তৈরি হয়।
2. এখান থেকেই বোঝা যায় কোন পণ্য কত তারিখের মধ্যে কিনতে হবে।

### ধাপ ২: RFQ ও Supplier Quotation
1. Material Request থেকে একাধিক সাপ্লায়ারকে **Request for Quotation** পাঠানো যায়।
2. সাপ্লায়ারদের দেওয়া দাম **Supplier Quotation** হিসেবে এন্ট্রি করে তুলনা করা যায়। *(বড়/ফর্মাল ভেন্ডর টেন্ডার হলে **Tender (Buying)** মডিউল ব্যবহার করা হয়।)*

### ধাপ ৩: Purchase Order ও Approval Notification
1. নির্বাচিত সাপ্লায়ারের নামে **Purchase Order** তৈরি হয় (`Inceptia Purchase Order` প্রিন্ট)।
2. সিস্টেমে **Inceptia Purchase Order Pending Approval** নোটিফিকেশন কনফিগার করা আছে, যাতে Purchase Manager অ্যালার্ট পান।

### ধাপ ৪: Purchase Receipt (Inventory-তে প্রভাব)
1. সাপ্লায়ার মাল পাঠালে Purchase Order থেকে **Create → Purchase Receipt** তৈরি করা হয়।
2. সাবমিট করলে **Inventory-তে নির্ধারিত গুদামে স্টক যোগ হয়** এবং স্টক ভ্যালুয়েশন আপডেট হয়।

### ধাপ ৫: Purchase Invoice ও Payment (Accounting-এ প্রভাব)
1. সাপ্লায়ারের বিল এলে **Create → Purchase Invoice** তৈরি ও সাবমিট করা হয়।
2. এতে Accounting-এ **Supplier Payable (Credit)** তৈরি হয়।
3. **Create → Payment** দিয়ে সাপ্লায়ারকে টাকা পরিশোধ করলে বিল `Paid` হয়।

---

## প্রিন্ট ফরম্যাট ও রিপোর্ট
- **Print Format:** `Inceptia Purchase Order`
- **Reports:** `Purchase Order Trends`, `Purchase Analytics`, `Purchase Order Items To Be Received`, `Supplier Quotation Comparison`

---

## কীভাবে টেস্ট করবেন
1. একটি **Material Request** বানিয়ে **Create → Purchase Order** করুন।
2. **Purchase Order** সাবমিট করে `Inceptia Purchase Order` প্রিন্ট দেখুন।
3. PO → **Purchase Receipt** (স্টক বৃদ্ধি চেক করুন) → **Purchase Invoice** → **Payment Entry** সম্পন্ন করুন।
