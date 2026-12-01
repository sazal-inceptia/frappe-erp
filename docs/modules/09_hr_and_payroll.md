# ৯. HR & Payroll (`/desk/hr-setup`)

## মডিউলের উদ্দেশ্য
**HR & Payroll** মডিউল কর্মীদের জীবনচক্র — নিয়োগ, প্রোফাইল ও ডকুমেন্ট ট্র্যাকিং, বায়োমেট্রিক হাজিরা, ছুটি, খরচ দাবি (Expense Claim), পারফরম্যান্স এবং মাসিক বেতন (Payroll) পরিচালনা করে।

---

## মূল DocTypes ও ফিচার
- **Employee & Department / Designation:** কর্মীর ব্যক্তিগত, চাকরির ও ব্যাংক তথ্য।
- **Employee Document Record & `Employee Document Expiry` রিপোর্ট:** NID, পাসপোর্ট, ড্রাইভিং লাইসেন্স বা চুক্তির মেয়াদ ট্র্যাকিং।
- **Biometric Device (ADMS) & Employee Checkin:** বায়োমেট্রিক অ্যাটেনডেন্স মেশিন ইন্টিগ্রেশন।
- **Shift & Attendance:** অফিস শিফট অনুযায়ী উপস্থিতি, দেরি (Late Entry), এবং Early Exit।
- **Leave Application (`Inceptia Leave Approval`):** ছুটির আবেদন ও অনুমোদন ওয়ার্কফ্লো।
- **Expense Claim:** কর্মীদের অফিসিয়াল খরচ দাবি ও পরিশোধ।
- **Salary Structure, Payroll Entry & Salary Slip (`Inceptia Salary Slip` প্রিন্ট):** মাসিক বেতন প্রসেস।

---

## বিস্তারিত Working Process

### ধাপ ১: Employee Onboarding ও Document Tracking
1. নতুন কর্মী যোগ দিলে **Employee** প্রোফাইল তৈরি হয় (Leave Policy, Shift, Salary Mode)।
2. কর্মীর গুরুত্বপূর্ণ ডকুমেন্ট ও তার `Expiry Date` **Employee Document Record**-এ রাখা হয়। মেয়াদ শেষ হওয়ার আগে **Employee Document Expiry** রিপোর্টে সতর্কতা পাওয়া যায়।

### ধাপ ২: Biometric ADMS Attendance → Checkin → Attendance
1. অফিসে থাকা **Biometric Device**-এ কর্মী পাঞ্চ করলে ADMS এন্ডপয়েন্ট (`inceptia_erp.adms`) ডেটা রিসিভ করে **Employee Checkin** (`IN`/`OUT`) তৈরি করে।
2. দিনের শেষে বা শিফট অনুযায়ী সিস্টেম Checkin লগ প্রসেস করে **Attendance** (`Present`, `Absent`, `Half Day`, `Work From Home`) তৈরি করে।

### ধাপ ৩: Leave Application Workflow
1. কর্মী `Leave Application` তৈরি করে **Actions → Submit for Approval** দেয় (`Pending Approval`) → `Leave Approver`-এর কাছে **Notification** যায়।
2. **Approve** করলে ছুটি সাবমিট হয়, কর্মীর Leave Balance কমে যায়, এবং ওই তারিখে Attendance অটো `On Leave` মার্ক হয়।

### ধাপ ৪: Payroll Processing (বেতন প্রসেস)
1. **Salary Structure Assignment:** প্রতিটি কর্মীর জন্য Basic, House Rent, Medical, Conveyance ইত্যাদি কম্পোনেন্টসহ বেতন কাঠামো অ্যাসাইন করা থাকে।
2. **Payroll Entry:** মাস শেষে কোম্পানি/ডিপার্টমেন্ট সিলেক্ট করে `Payroll Entry` রান করলে:
   - Attendance ও Leave Without Pay (LWP) অনুযায়ী কাজের দিন হিসাব হয়।
   - Loan Management থেকে বকেয়া কিস্তি (যদি Payroll deduction চালু থাকে) কাটা হয়।
   - সব কর্মীর **Salary Slip** (`Inceptia Salary Slip` প্রিন্ট) একসাথে তৈরি ও সাবমিট হয়।
3. **Accounting Posting:** বেতনের মোট খরচ (`Salary Expense`) ও পেমেন্ট (`Bank/Payable`) Accounting-এ অটো জার্নাল হিসেবে পোস্ট হয়।

---

## কীভাবে টেস্ট করবেন
1. **Employee** লিস্ট ও **Employee Document Expiry** রিপোর্ট দেখুন।
2. একটি **Leave Application** বানিয়ে `Draft → Pending Approval → Approved` ওয়ার্কফ্লো টেস্ট করুন।
3. একটি **Salary Slip** খুলে **Print** (`Inceptia Salary Slip`) দেখুন।
