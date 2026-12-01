# ১৪. System (`/desk/build`)

## মডিউলের উদ্দেশ্য
**System** মডিউল হলো পুরো ERP-এর অ্যাডমিনিস্ট্রেশন, সিকিউরিটি, ইউজার ও রোল পারমিশন, অটোমেশন ওয়ার্কফ্লো, নোটিফিকেশন এবং ব্যাকগ্রাউন্ড জব মনিটরিং সেন্টার।

---

## মূল ফিচার ও উপাদান
- **User & Role Permissions:** কে কোন অ্যাপ, ডকুমেন্ট, ও ডেটা দেখতে/এডিট করতে পারবে তা নিয়ন্ত্রণ।
- **Clean Desk Access Control (`inceptia_erp/boot.py`):** Role অনুযায়ী Desk-এ অ্যাপ দেখানো/লুকানো।
- **Workflow & Notification:** অনুমোদন ধাপ ও অটো অ্যালার্ট (`workflows.py`)।
- **Print Format & Letter Head:** `Inceptia Official Letterhead` ও কাস্টম প্রিন্ট ডিজাইন (`print_formats.py`)।
- **Scheduled Job Log & Error Log:** ডেইলি ব্যাকগ্রাউন্ড জব ও সিস্টেম হেলথ মনিটরিং।
- **Data Import:** Excel/CSV থেকে বাল্ক মাস্টার ডেটা আপলোড।

---

## বিস্তারিত Working Process

### ধাপ ১: Role-Based Clean Desk Access
- সিস্টেমে প্রতি ইউজারের **Role** (যেমন: `Sales User`, `Purchase Manager`, `Accounts User`, `HR Manager`, `System Manager`) থাকে।
- আমাদের `inceptia_erp/boot.py` ইউজার লগইন করার সময় তার Role চেক করে Main Desk-এ শুধু তার কাজের মডিউলগুলোই দেখায় (যেমন Sales User অপ্রয়োজনীয় Accounting বা HR দেখে না; Administrator সব দেখে)।

### ধাপ ২: Workflows & Notifications
- `Purchase Order`, `Operational Expense Entry`, `Leave Application`, `Loan`, ও `Tender`-এ অ্যাক্টিভ ওয়ার্কফ্লো ও নোটিফিকেশন কনফিগার করা আছে।
- ইউজার `Pending Approval` বা `Technical Review` স্টেজে পাঠালে সংশ্লিষ্ট ম্যানেজারের বেল আইকনে (`Notification Log`) অ্যালার্ট চলে যায়।

### ধাপ ৩: Background Scheduler
- Frappe worker ব্যাকগ্রাউন্ডে নিয়মিত ডেইলি/আওয়ারলি জব চালায় (যেমন: `send_tender_expiry_and_deadline_alerts`)।
- **Scheduled Job Log** ওপেন করলে কোন জব কখন রান হয়েছে এবং সফল হয়েছে কিনা দেখা যায়।

---

## কীভাবে টেস্ট করবেন
1. **User** লিস্ট ও Role Permissions চেক করুন।
2. **Workflow** লিস্টে গিয়ে `Inceptia Tender Approval`, `Inceptia Operational Expense Approval`, `Inceptia Leave Approval`, `Inceptia Loan Approval` দেখুন।
3. **Scheduled Job Log** ও **Error Log** চেক করে সিস্টেমের হেলথ দেখুন।
