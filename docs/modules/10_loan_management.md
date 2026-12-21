# ১০. Loan Management (`/app/lending`)

## মডিউলের উদ্দেশ্য
**Loan Management (Lending)** মডিউল কোম্পানির পক্ষ থেকে কর্মীদের (Employee Loan / Advance) অথবা কাস্টমারদের দেওয়া লোনের আবেদন, অনুমোদন, বিতরণ, সুদ হিসাব এবং কিস্তি আদায় পরিচালনা করে।

---

## মূল DocTypes ও ফিচার
- **Loan Product:** লোনের ধরন, সুদের হার (Rate of Interest), সর্বোচ্চ সীমা এবং লোন/ইন্টারেস্ট/রিসিভেবল অ্যাকাউন্ট।
- **Loan Application:** প্রাথমিক লোনের আবেদন।
- **Loan (`Inceptia Loan Approval` workflow):** অনুমোদিত লোন ও কিস্তির সিডিউল (Repayment Schedule)।
- **Loan Disbursement:** আবেদনকারীকে টাকা প্রদান (Bank/Cash থেকে)।
- **Loan Repayment:** কিস্তি আদায় ও মূলধন/সুদ সমন্বয়।

---

## বিস্তারিত Working Process

### ধাপ ১: Loan Product Setup
- প্রতিটি লোন স্কিমের জন্য **Loan Product** সেট করা থাকে (যেমন: *Employee Personal Loan*, সুদের হার ০% বা ৫%, Disbursement Account ও Loan Account)।

### ধাপ ২: Loan Application & Approval Workflow
1. কর্মী বা কাস্টমারের জন্য **Loan** (বা `Loan Application` → `Loan`) তৈরি করা হয় — পরিমাণ, কিস্তির সংখ্যা বা মাসিক কিস্তির পরিমাণ (`Repayment Method`) দিয়ে।
2. `Loan Officer` / `Accounts User` **Actions → Submit for Approval** দিলে স্ট্যাটাস `Pending Approval` হয় এবং `Loan Manager`-এর কাছে **Notification** যায়।
3. `Loan Manager` **Approve** করলে লোনটি সাবমিট (`Sanctioned`) হয় এবং **Inceptia Executive** ড্যাশবোর্ডের `Inceptia Sanctioned Loans` কার্ডে যুক্ত হয়।

### ধাপ ৩: Loan Disbursement (টাকা বিতরণ)
1. অনুমোদিত লোন থেকে **Create → Loan Disbursement** তৈরি ও সাবমিট করা হয়।
2. এতে Accounting-এ `Loan Account (Debit)` ↔ `Bank/Cash Account (Credit)` পোস্ট হয় এবং মাসওয়ারি **Repayment Schedule** (কিস্তির তারিখ, Principal, Interest) তৈরি হয়।

### ধাপ ৪: Loan Repayment (কিস্তি পরিশোধ)
1. কিস্তির তারিখে **Loan Repayment** সাবমিট করলে (অথবা Payroll-এ Salary Slip থেকে অটো কাটলে) বকেয়া লোনের পরিমাণ কমে যায়।
2. সুদ ও মূল টাকা আলাদাভাবে Accounting লেজারে সমন্বয় হয়, এবং সম্পূর্ণ পরিশোধ হলে লোন `Loan Closure Requested / Closed` হয়।

---

## কীভাবে টেস্ট করবেন
1. `/app/lending` ওপেন করে **Loan Product** ও **Loan** লিস্ট দেখুন।
2. একটি **Loan** তৈরি করে **Actions → Submit for Approval → Approve** ওয়ার্কফ্লো টেস্ট করুন।
3. অনুমোদিত লোনের **Repayment Schedule** ও **Loan Disbursement** যাচাই করুন।
