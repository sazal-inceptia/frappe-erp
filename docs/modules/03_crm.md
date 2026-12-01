# ৩. CRM (`/desk/crm`)

## মডিউলের উদ্দেশ্য
**CRM (Customer Relationship Management)** মডিউলের কাজ হলো সম্ভাব্য কাস্টমার (Lead) সংগ্রহ করা, তাদের সাথে ফলো-আপ ট্র্যাক করা এবং ডিল কনভার্ট করে **Sales** মডিউলে পাঠানো।

---

## মূল DocTypes ও ফিচার
- **Lead:** প্রথমিক সম্ভাব্য কাস্টমার (নাম, কোম্পানি, ফোন, ইমেইল, সোর্স)।
- **Opportunity:** যে লিডের কাছে বিক্রি করার বাস্তব সুযোগ তৈরি হয়েছে (সম্ভাব্য মূল্য, তারিখ, স্টেজ)।
- **Customer:** কনভার্ট হওয়া স্থায়ী কাস্টমার।
- **Prospect & Campaign:** মার্কেটিং ক্যাম্পেইন ও লিড সোর্স ট্র্যাকিং।
- **Notes / Communication / ToDo:** কল, মিটিং ও ফলো-আপ লগ।

---

## বিস্তারিত Working Process

### ধাপ ১: Lead তৈরি ও Qualification
1. ফোন কল, ওয়েবসাইট ফর্ম, ইভেন্ট বা রেফারেন্স থেকে নতুন ক্লায়েন্টের তথ্য **Lead** হিসেবে এন্ট্রি হয়।
2. সেলস এজেন্ট কল/মিটিং করে Lead-এর ভেতর নোট ও পরবর্তী ফলো-আপ টাস্ক (`ToDo`) রাখে।
3. ক্লায়েন্ট আগ্রহী হলে Lead-এর স্ট্যাটাস `Interested` / `Opportunity` হয়।

### ধাপ ২: Opportunity তৈরি ও Pipeline ট্র্যাকিং
1. Lead থেকে **Create → Opportunity** ক্লিক করলে তথ্যগুলো অটো কপি হয়ে নতুন Opportunity তৈরি হয়।
2. Opportunity-তে কোন আইটেম বা সার্ভিস চাচ্ছে, সম্ভাব্য বাজেট (`Opportunity Amount`), এবং `Sales Stage` (`Prospecting`, `Qualification`, `Proposal/Price Quote`, `Negotiation`) সেট করা হয়।

### ধাপ ৩: Sales মডিউলে রূপান্তর (Conversion)
1. ক্লায়েন্ট প্রাইস চাইলে Opportunity থেকে সরাসরি **Create → Quotation** তৈরি করা যায়।
2. ডিল পাকা হলে বা কোটেশন কনফার্ম হলে Lead/Opportunity থেকে অটো **Customer** তৈরি হয়ে Sales ও Accounting মডিউলে যুক্ত হয়।
3. ডিল না হলে `Lost` মার্ক করে `Lost Reason` লিখে রাখা যায়, যা ভবিষ্যতে সেলস অ্যানালিটিক্সে কাজে লাগে।

---

## অন্যান্য মডিউলের সাথে সংযোগ
- **Sales:** Opportunity → `Quotation` → `Sales Order`।
- **Accounting:** তৈরি হওয়া `Customer`-এর বিপরীতে বিলিং ও রিসিভেবল লেজার চলে।

---

## কীভাবে টেস্ট করবেন
1. নতুন একটি **Lead** তৈরি করুন এবং একটি Follow-up Note যোগ করুন।
2. Lead থেকে **Create → Opportunity** তৈরি করে পরিমাণ ও স্টেজ দিন।
3. Opportunity থেকে **Create → Quotation** ও **Customer** তৈরি হওয়া যাচাই করুন।
