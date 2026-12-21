# ইনসেপ্টিয়া ইআরপি (INCEPTIA ERP) — টেন্ডার ম্যানেজমেন্ট প্রসেস (বাংলা ডকুমেন্টেশন)

এই ডকুমেন্টে **Selling-Side Tender (টেন্ডারে অংশগ্রহণ/বিডিং)** এবং **Buying-Side Tender (ভেন্ডরদের কাছ থেকে টেন্ডার আহ্বান)**—উভয় প্রক্রিয়ার ধাপে ধাপে কার্যপ্রণালী ও ERP ইন্টিগ্রেশন বর্ণনা করা হলো।

---

## ১. Selling-Side Tender প্রসেস (যখন আমাদের কোম্পানি অন্য প্রতিষ্ঠানের টেন্ডারে Bid করবে)

### ধাপ ১: টেন্ডার এন্ট্রি ও নিবন্ধন (`Draft` -> `Preparing`)
1. সরকারি (e-GP) বা কর্পোরেট টেন্ডার বিজ্ঞপ্তি পাওয়ার পর **`Tender`** ডকটাইপে নতুন রেকর্ড তৈরি করতে হবে।
2. `Tender Type` হিসেবে **`Selling (Bid Participation)`** সিলেক্ট করতে হবে।
3. `Tender Reference / e-GP ID`, `Tender Title`, `Tender Method` (OTM / LTM / RFP / Direct), `Customer / Procuring Entity`, `Publication Date`, **`Submission Deadline`**, `Opening Date`, এবং `Estimated Value` পূরণ করতে হবে।
4. একজন **`Bid Manager`** (দায়িত্বপ্রাপ্ত কর্মকর্তা) অ্যাসাইন করতে হবে।

### ধাপ ২: এলিজিবিলিটি ও ডকুমেন্ট চেকলিস্ট যাচাই
1. `Document Checklist` টেবিলে টেন্ডারের সব আবশ্যিক কাগজপত্র (যেমন: Trade License, TIN, VAT/BIN, Bank Solvency, Audit Report, Experience Certificate, Technical Specification) যোগ করতে হবে।
2. প্রতিটি ডকুমেন্ট প্রস্তুত ও যাচাই শেষে `Status` = `Verified` করে মূল ফাইল `Attachment`-এ আপলোড করতে হবে।

### ধাপ ৩: EMD / Bid Bond / ব্যাংক গ্যারান্টি ব্যবস্থাপনা
1. টেন্ডারে অংশগ্রহণের জন্য কোনো জামানত (EMD / Bid Bond) বা ব্যাংক গ্যারান্টি (BG) জমা দিলে তা **`Security Deposits`** টেবিলে এন্ট্রি করতে হবে।
2. `Security Type` (`EMD / Bid Bond`, `Performance Guarantee (PG)`, `Bank Guarantee (BG)`), `Mode` (`Pay Order / Bank Guarantee / Cash`), `Bank`, `Instrument No`, `Amount`, `Issue Date`, এবং **`Expiry Date`** উল্লেখ করতে হবে।
3. মেয়াদ শেষ হওয়ার আগে বা রিফান্ডের জন্য **`Tender Security Expiry`** রিপোর্ট থেকে নিয়মিত মনিটর করা যাবে।

### ধাপ ৪: BOQ ও দর নির্ধারণ (`Preparing` -> `Submitted`)
1. `BOQ Items` টেবিলে টেন্ডারের আইটেম, পরিমাণ (`Qty`), এবং উদ্ধৃত দর (`Quoted Rate`) বসালে সিস্টেম স্বয়ংক্রিয়ভাবে মোট উদ্ধৃত মূল্য (`Quoted Value`) হিসাব করবে।
2. সব ডকুমেন্ট ও দর যাচাই হয়ে গেলে স্ট্যাটাস **`Submitted`** করতে হবে।

### ধাপ ৫: ফলাফল ও ERP রূপান্তর (`Won / Awarded` বা `Lost`)
- টেন্ডার জিতলে স্ট্যাটাস **`Won / Awarded`** করে (প্রয়োজনে Performance Guarantee / PG এন্ট্রি করে) ফর্মের উপরের বাটন থেকে **১ ক্লিকেই**:
  - **`Create Quotation`** -> সরাসরি `Quotation` তৈরি হবে।
  - **`Create Sales Order`** -> সরাসরি `Sales Order` তৈরি হবে (যা পরবর্তীতে Delivery Note, Sales Invoice ও Accounting-এর সাথে যুক্ত হবে)।
- টেন্ডার না পেলে স্ট্যাটাস **`Lost`** করে EMD রিফান্ড ট্র্যাক করতে হবে।

---

## ২. Buying-Side Tender প্রসেস (যখন আমাদের কোম্পানি ভেন্ডরদের কাছ থেকে টেন্ডার নেবে)

### ধাপ ১: টেন্ডার প্রকাশ (`Draft` -> `Published / Preparing`)
1. **`Tender`** ডকটাইপে `Tender Type` = **`Buying (Vendor Tender)`** সিলেক্ট করতে হবে।
2. প্রকিউরমেন্টের `BOQ Items` (আইটেম, পরিমাণ, প্রাক্কলিত দর) এবং `Submission Deadline` দিয়ে টেন্ডার প্রস্তুত করতে হবে।

### ধাপ ২: ভেন্ডর বিড সংগ্রহ ও মূল্যায়ন (`Under Evaluation`)
1. নির্ধারিত সময়ের মধ্যে যেসব সাপ্লায়ার দরপত্র জমা দেবে, তাদের তথ্য **`Vendor Bids`** টেবিলে এন্ট্রি করতে হবে:
   - `Supplier`
   - `Technical Score (0-100)` ও `Technically Qualified?`
   - `Quoted Amount` এবং `Delivery Days`
2. সিস্টেম সেভ করার সময় স্বয়ংক্রিয়ভাবে কারিগরি যোগ্যতা ও সর্বনিম্ন দরের ভিত্তিতে **`Rank` (১, ২, ৩...)** নির্ধারণ করবে।

### ধাপ ৩: Comparative Statement (CS) ও অনুমোদন
- **`Tender Comparative Statement`** রিপোর্ট ওপেন করে সব সাপ্লায়ারের কারিগরি নম্বর, উদ্ধৃত মূল্য ও র‍্যাংক পাশাপাশি তুলনা করা যাবে।
- অনুমোদিত সাপ্লায়ারের পাশে **`Selected / Awarded`** টিক চিহ্ন দিয়ে `Awarded Supplier` সিলেক্ট করতে হবে এবং স্ট্যাটাস **`Won / Awarded`** করতে হবে।

### ধাপ ৪: Purchase Order (PO) তৈরি
- অনুমোদনের পর ফর্মের উপরের **`Create Purchase Order`** বাটনে ক্লিক করলে নির্বাচিত সাপ্লায়ার ও BOQ আইটেমসহ সরাসরি **`Purchase Order`** তৈরি হবে (যা পরে GRN, Purchase Invoice ও অ্যাকাউন্টিং-এর সাথে যুক্ত হবে)।

---

## ৩. রিপোর্টিং ও মনিটরিং
1. **`Tender Pipeline and Win Loss`:** চলমান, জয়ী ও পরাজিত টেন্ডারের সংখ্যা ও মোট মূল্য বিশ্লেষণ।
2. **`Tender Comparative Statement`:** Buying-side টেন্ডারে ভেন্ডরদের দর ও স্কোরের তুলনামূলক বিবরণী (CS)।
3. **`Tender Security Expiry`:** Active, Expiring Soon ও Expired EMD/BG/PG জামানতের তালিকা ও রিফান্ড স্ট্যাটাস।


---

## ৫ মিনিটের Boss / Client Demo Script

1. **Main Desk & Clean Navigation (৩০ সেকেন্ড):**
   - `/desk` ওপেন করে দেখান: Core modules (`Inceptia Executive`, `Accounting`, `CRM`, `Sales`, `Purchase`, `Inventory`, `Projects`, `Tender`, `HR & Payroll`, ইত্যাদি) একদম পরিষ্কার ও role-based।
2. **Tender Management Workspace (১ মিনিট):**
   - **Tender** আইকনে ক্লিক করে `Tender Management` ওয়ার্কস্পেস দেখান — Active Tenders, Won Tenders, Quoted Pipeline, ও ৩টি ডাইরেক্ট রিপোর্ট লিংক।
3. **Selling Tender Flow — `TND-2026-00001` (১.৫ মিনিট):**
   - `TND-2026-00001` ওপেন করে **BOQ Items**, **Document Checklist** (mandatory validation), ও **Security Deposits (EMD/BG)** দেখান।
   - **Actions** মেনু থেকে **Inceptia Tender Approval** workflow দেখান (`Draft → Technical Review → Approved to Bid → Submitted → Won / Awarded`)।
   - **Create** বাটন থেকে ১-ক্লিকে **Create Quotation**, **Create Sales Order**, **Create Project**, এবং **Create Security Payment** দেখান।
   - **Print** ক্লিক করে **Inceptia Tender Summary** প্রিন্ট ফরম্যাট দেখান।
4. **Buying Tender & Comparative Statement — `TND-2026-00002` (১ মিনিট):**
   - `TND-2026-00002` ওপেন করে **Vendor Bids** (auto L1/L2 ranking by technical qualification + price) দেখান।
   - **Create → Create Purchase Order** এবং **Print → Inceptia Tender Comparative Statement** দেখান।
5. **Management Reports & Alerts (১ মিনিট):**
   - ৩টি রিপোর্ট (`Tender Pipeline and Win Loss`, `Tender Comparative Statement`, `Tender Security Expiry`) দেখান এবং জানান যে সাবমিশন ডেডলাইন (৩ দিন আগে) ও সিকিউরিটি এক্সপায়ারি (১৫ দিন আগে) অটো ডেইলি নোটিফিকেশন দেয়।
