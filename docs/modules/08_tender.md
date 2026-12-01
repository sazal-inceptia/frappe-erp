# ৮. Tender (`/desk/tender-management`)

## মডিউলের উদ্দেশ্য
**Tender Management** হলো Inceptia ERP-এর একটি বিশেষায়িত মডিউল যা **Selling Tender** (সরকারি/কর্পোরেট বিডিংয়ে অংশ নেওয়া) এবং **Buying Tender** (ভেন্ডরদের কাছ থেকে বিড নিয়ে তুলনামূলক বিবরণী বা CS তৈরি করা) — দুটি প্রক্রিয়াই এন্ড-টু-এন্ড পরিচালনা করে। *(অতিরিক্ত বাংলা ডক: `docs/TENDER_MANAGEMENT_PROCESS_BN.md`)*

---

## মূল DocTypes ও ফিচার
- **Tender:** মূল ডকুমেন্ট (`Selling (Bid Participation)` বা `Buying (Vendor Tender)`)।
- **Tender BOQ Item:** আইটেম, পরিমাণ, Estimated Rate, Quoted Rate ও অটো Amount হিসাব।
- **Tender Document Item:** বাধ্যতামূলক কাগজপত্রের চেকলিস্ট (TIN, BIN, Trade License, Audit Report ইত্যাদি)।
- **Tender Security Deposit:** EMD / Bid Bond, Performance Guarantee (PG), ও Bank Guarantee (BG) — ব্যাংক, ইন্সট্রুমেন্ট নম্বর, ইস্যু ও এক্সপায়ারি ডেট, রিলিজ স্ট্যাটাস।
- **Tender Vendor Bid:** ভেন্ডরদের বিড, Technical Score, Qualified চেক, Quoted Amount, Delivery Days ও অটো **L1/L2 Rank**।
- **Workflow (`Inceptia Tender Approval`):** `Draft → Technical Review → Approved to Bid → Submitted → Won / Awarded` / `Lost`।
- **1-Click Conversions (`Create` মেনু):** `Create Quotation`, `Create Sales Order`, `Create Project`, `Create Purchase Order`, `Create Security Payment`।
- **Print Formats:** `Inceptia Tender Summary` (ডিফল্ট), `Inceptia Tender Comparative Statement`।
- **Reports:** `Tender Pipeline and Win Loss`, `Tender Comparative Statement`, `Tender Security Expiry`।

---

## বিস্তারিত Working Process

### ক. Selling Tender (নিজেরা বিড করার প্রক্রিয়া)
1. **Preparation:** `Tender Type = Selling (Bid Participation)` সিলেক্ট করে Customer/Procuring Entity, Tender Reference, Method (`OTM`/`LTM`/`RFP`), Deadline, ও **BOQ Items** এন্ট্রি করা হয়। সিস্টেম অটো `Quoted Value` হিসাব করে।
2. **Mandatory Checklist Validation:** `Document Checklist`-এ `Is Mandatory` টিক দেওয়া কোনো ডকুমেন্ট `Pending` থাকলে সিস্টেম `Submitted` বা `Won / Awarded` স্ট্যাটাসে সেভ করতে দেয় না।
3. **Security Deposit & Payment Entry:** `Security Deposits` টেবিলে EMD/BG এন্ট্রি করে **Create → Create Security Payment** ক্লিক করলে Accounting-এ `Payment Entry` তৈরি হয়।
4. **Approval Workflow:** `Draft` → **Submit for Review** (`Sales Manager` নোটিফিকেশন পায়) → **Approve for Submission** (`Approved to Bid`) → **Mark Submitted** → **Mark Won / Mark Lost**। Workflow পরিবর্তনের সাথে `status` ফিল্ড অটো সিঙ্ক থাকে।
5. **Post-Award Conversion:** টেন্ডার জিতলে **Create** বাটন থেকে ১-ক্লিকে **Quotation**, **Sales Order**, বা **Project** তৈরি হয়।

### খ. Buying Tender (ভেন্ডর সিলেকশন ও CS প্রক্রিয়া)
1. **RFQ / Tender Scope:** `Tender Type = Buying (Vendor Tender)` সিলেক্ট করে BOQ আইটেম দেওয়া হয়।
2. **Vendor Bids & Auto L1/L2 Ranking:** অংশগ্রহণকারী সাপ্লায়ারদের কোটেশন ও Technical Score এন্ট্রি করে সেভ করলে সিস্টেম `is_technically_qualified = 1` বিডগুলোকে সর্বনিম্ন `quoted_amount` (এবং টাই হলে সর্বোচ্চ `technical_score`) অনুযায়ী অটো **Rank 1 (L1), 2 (L2)...** করে দেয়। অযোগ্যদের Rank `0` হয়।
3. **Comparative Statement (CS):** **Print → Inceptia Tender Comparative Statement** এবং `Tender Comparative Statement` রিপোর্টে পুরো তুলনা দেখা যায়।
4. **Award & PO:** নির্বাচিত ভেন্ডরে `Is Selected` / `Awarded Supplier` সেট করে **Create → Create Purchase Order** দিলে সরাসরি PO তৈরি হয়।

### গ. Daily Automated Alerts (Scheduler)
- প্রতিদিন ব্যাকগ্রাউন্ডে `send_tender_expiry_and_deadline_alerts` রান হয়ে:
  - যেসব ওপেন টেন্ডারের `submission_deadline` আগামী **৩ দিনের মধ্যে**, তার জন্য `Notification Log` অ্যালার্ট পাঠায়।
  - যেসব Active Security Deposit-এর `expiry_date` আগামী **১৫ দিনের মধ্যে** (বা মেয়াদোত্তীর্ণ), তার জন্য অ্যালার্ট পাঠায়।

---

## কীভাবে টেস্ট করবেন
1. `TND-2026-00001` (Selling) খুলে **Create** মেনু (Quotation / SO / Project / Security Payment), **Print** (`Inceptia Tender Summary`), এবং **Actions** workflow দেখুন।
2. `TND-2026-00002` (Buying) খুলে Vendor Bids ranking, **Create → Purchase Order**, ও **Print → Inceptia Tender Comparative Statement** দেখুন।
3. ৩টি Tender রিপোর্ট রান করে দেখুন।
