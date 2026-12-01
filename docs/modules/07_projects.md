# ৭. Projects (`/desk/projects`)

## মডিউলের উদ্দেশ্য
**Projects** মডিউল কোম্পানির যেকোনো প্রজেক্ট (টেন্ডার, সফটওয়্যার, কনস্ট্রাকশন, ইন্সটলেশন বা সার্ভিস)-এর সময়সীমা, টাস্ক, টিম মেম্বারদের কর্মঘণ্টা, খরচ এবং লাভ-ক্ষতি ট্র্যাক করে।

---

## মূল DocTypes ও ফিচার
- **Project:** মূল প্রজেক্ট (Customer, Expected Start/End Date, `% Complete`, `Estimated Costing`, Total Billed/Cost)।
- **Task:** প্রজেক্টের প্রতিটি কাজের ধাপ; এতে আমাদের কাস্টম **Checklist & Sub-items** (`Task Checklist Item`) টেবিল যুক্ত আছে।
- **Timesheet:** কর্মীরা কোন প্রজেক্ট/টাস্কে কত ঘণ্টা কাজ করল তার লগ।
- **Activity Type & Cost:** কাজের ধরন অনুযায়ী ঘণ্টাভিত্তিক বিলিং ও কস্টিং রেট।
- **Reports:** `Project Resource Allocation`, `Team Productivity`, `Project Profitability`, `Gantt Chart`।

---

## বিস্তারিত Working Process

### ধাপ ১: Project তৈরি
1. **Tender** (`Create → Create Project`), **Sales Order**, অথবা সরাসরি **Projects** থেকে নতুন `Project` তৈরি হয়।
2. প্রজেক্টে Customer, বাজেট (`Estimated Costing`), শুরুর ও শেষের তারিখ সেট করা হয়।

### ধাপ ২: Task ও Checklist ব্রেকডাউন
1. বড় প্রজেক্টকে ছোট ছোট **Task**-এ ভাগ করা হয় (এবং প্রয়োজনে Parent/Child Task ট্রি বানানো হয়)।
2. প্রতিটি Task-এর ভেতরে **Checklist & Sub-items** টেবিলে সাব-আইটেম লিখে টিক দিয়ে প্রগ্রেস মেইনটেইন করা যায়।
3. Task-গুলো `Open → Working → Pending Review → Completed` ধাপে এগোয়, এবং Task কমপ্লিট হলে Project-এর `% Complete` অটো আপডেট হয়।

### ধাপ ৩: Timesheet ও Resource Tracking
1. প্রজেক্ট টিমের সদস্যরা **Timesheet** সাবমিট করে (কোন Task-এ কত ঘণ্টা কাজ করেছে, Billable কিনা)।
2. সাবমিট হলে প্রজেক্টের `Total Costing Amount` ও `Total Billable Amount` আপডেট হয়।
3. Timesheet থেকে কাস্টমারকে সরাসরি **Sales Invoice** বিল করা যায়।

### ধাপ ৪: Expense & Profitability Analysis
- প্রজেক্টের সাথে লিংক করে করা `Purchase Order`, `Purchase Invoice`, `Stock Entry`, এবং `Timesheet` কস্ট একত্রিত হয়ে প্রজেক্টের আসল লাভ-ক্ষতি (**Project Profitability**) দেখায়।
- **Project Resource Allocation** ও **Team Productivity** রিপোর্ট দিয়ে ম্যানেজমেন্ট বোঝে কে কোন প্রজেক্টে ব্যস্ত আছে।

---

## কীভাবে টেস্ট করবেন
1. একটি **Project** ওপেন করুন (বা `TND-2026-00001` থেকে `Create Project` দিয়ে বানান)।
2. ভেতরে একটি **Task** খুলে **Checklist & Sub-items** যোগ করে সেভ করুন।
3. একটি **Timesheet** সাবমিট করে **Project Resource Allocation** ও **Team Productivity** রিপোর্ট রান করুন।
