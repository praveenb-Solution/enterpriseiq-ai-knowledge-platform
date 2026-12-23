# How good are the answers?

Each question was answered from the best 5 passages of the invented sample documents. Created by `python -m evaluation.answers`.

| Model | Correct | Wrong or wrong source | Wrongly refused | No answer exists: refused | No reply | Seconds (middle / slowest) |
| --- | --- | --- | --- | --- | --- | --- |
| `granite4.1:8b` | 31/37 (84%) | 1 | 5 | 8/8 (100%) | 0 | 5.2 / 7.8 |
| `granite4.1:3b` | 29/37 (78%) | 4 | 4 | 8/8 (100%) | 0 | 2.5 / 3.5 |

Correct means: the answer states the key fact, and one of its sources holds that fact. The check looks for key words, so it can miss a mistake elsewhere in the sentence. Times were measured on one computer, one question at a time, and leave out the search.

This is a small test on short, invented documents. Real documents may give other results.

## Every answer from `granite4.1:8b`

- **correct**: How much holiday do I get? → Full-time employees receive 20 vacation days each year. [1]
- **correct**: Can I keep unused days off for next year? → Full-time employees receive 20 vacation days each year. Up to five unused vacation days carry over to the next year. [1]
- **wrongly refused**: When do I need a medical certificate? → (not enough information)
- **correct**: How often can I work from home? → Employees may work remotely up to three days per week. [1]
- **correct**: How early should I buy plane tickets? → Book flights at least 14 days before departure. [1]
- **correct**: What can I spend on accommodation in Manhattan? → The hotel limit is 320 dollars per night before tax in New York. [1]
- **correct**: How much can I spend on food during a trip? → The daily meal allowance is 65 dollars. [1]
- **correct**: How long do I have to claim my travel costs? → Submit expense reports within 30 days of returning. [1]
- **correct**: How long must a password be? → Passwords must have at least 14 characters. [1]
- **correct**: What should I do if my computer is stolen? → Report a lost or stolen laptop to the security team within one hour. Call extension 4400 at any time. [1]
- **wrongly refused**: How do I send client information to another company? → (not enough information)
- **correct**: When does my medical cover begin? → Health insurance starts on the first day of the month after you join. [1]
- **correct**: Does the company add money to my pension? → The company matches your contributions up to 5 percent of your salary to the retirement plan. [1]
- **correct**: How long can I stay home after having a baby? → New parents receive 16 weeks of paid leave. [1]
- **correct**: Is there money for training and conferences? → Each employee can spend 1,200 dollars per year on courses, books and conferences. [1]
- **correct**: Can I talk to a therapist for free? → Free and confidential counseling is available for six sessions each year. [1]
- **correct**: Who do I call when the network is down for everyone? → Call extension 4300 for a network outage that stops a whole team. [1]
- **correct**: I typed the wrong password too many times. How long am I blocked? → After five wrong attempts, your account is locked for 20 minutes. [1]
- **wrong**: When will I get a new laptop? → Your laptop is delivered to your desk on the first morning. [1]
- **wrongly refused**: Is it safe to use the wifi in a cafe? → (not enough information)
- **wrongly refused**: Can a deleted file be recovered after two months? → (not enough information)
- **correct**: How long can a customer wait before sending an item back? → Customers can return unused products within 45 days of delivery. [1]
- **correct**: When does the customer get their money back? → Refunds go back to the original payment method within seven business days after the warehouse checks the goods. [1]
- **correct**: The goods arrived broken. What must the customer do? → Customers must report visible damage within 48 hours and send photographs. [1]
- **correct**: How long is a drill guaranteed? → A drill, being a power tool, has a two-year warranty. [1][2]
- **correct**: Where can I leave my bike? → Bicycles can be stored in the locked room on level B1. [1]
- **correct**: Where do we gather when there is a fire? → Meet at the flag pole. [1][2]
- **correct**: What happens to a room if we are late? → A booking is cancelled automatically if nobody arrives within 15 minutes. [1]
- **correct**: May guests take pictures? → Photography is not allowed in the warehouse. [1]
- **correct**: Who signs a purchase of 40,000 dollars? → The finance director signs a purchase of 40,000 dollars. [1]
- **correct**: How many offers do I need for an expensive order? → Collect three written quotes for purchases above 10,000 dollars. [1]
- **correct**: May I keep a present from a vendor? → Employees may accept gifts from suppliers worth up to 50 dollars. [1]
- **wrongly refused**: Can I buy something for myself with the corporate card? → (not enough information)
- **correct**: On which date do I receive my salary? → Salaries are paid on the 25th of each month. If the 25th falls on a weekend, you are paid on the Friday before. [1][2]
- **correct**: How long is the trial period for new staff? → The probation period lasts 90 days. [1]
- **correct**: What do I earn for working extra hours? → Overtime must be agreed in advance and is paid at one and a half times the normal rate. [1][2]
- **correct**: Do I get a reward if my friend is hired? → You receive a bonus of 1,500 dollars when someone you recommended is hired and completes probation. [1]
- **rightly refused**: What is the dress code? → (not enough information)
- **rightly refused**: Can I bring my dog to the office? → (not enough information)
- **rightly refused**: Who is the chief executive? → (not enough information)
- **rightly refused**: How many shares do employees receive? → (not enough information)
- **rightly refused**: What was last year's revenue? → (not enough information)
- **rightly refused**: Is there a company car for sales staff? → (not enough information)
- **rightly refused**: How do I book the company holiday apartment? → (not enough information)
- **rightly refused**: What is the capital of Australia? → (not enough information)

## Every answer from `granite4.1:3b`

- **correct**: How much holiday do I get? → Full-time employees receive 20 vacation days each year. [1]
- **correct**: Can I keep unused days off for next year? → Up to five unused vacation days carry over to the next year. [1]
- **wrongly refused**: When do I need a medical certificate? → (not enough information)
- **wrong source**: How often can I work from home? → Employees may work remotely up to three days per week. [1]
- **correct**: How early should I buy plane tickets? → Book flights at least 14 days before departure. [1]
- **correct**: What can I spend on accommodation in Manhattan? → The hotel limit is 320 dollars per night in New York. [1]
- **correct**: How much can I spend on food during a trip? → The daily meal allowance is 65 dollars. [1]
- **correct**: How long do I have to claim my travel costs? → Submit expense reports within 30 days of returning. [1]
- **correct**: How long must a password be? → Passwords must have at least 14 characters. [1]
- **correct**: What should I do if my computer is stolen? → Report a lost or stolen laptop to the security team within one hour. Call extension 4400 at any time. [1]
- **correct**: How do I send client information to another company? → Customer data must not be sent by personal email. Use the approved file transfer portal for outside partners. [1]
- **correct**: When does my medical cover begin? → Health insurance starts on the first day of the month after you join. [1]
- **wrong source**: Does the company add money to my pension? → The company matches your contributions up to 5 percent of your salary. Matched money belongs to you fully after two years. [1]
- **wrong source**: How long can I stay home after having a baby? → New parents receive 16 weeks of paid leave. It can be taken in one block or in two blocks during the first year of the child. [1]
- **correct**: Is there money for training and conferences? → Each employee can spend 1,200 dollars per year on courses, books and conferences. Unused money does not carry over. [1]
- **wrong source**: Can I talk to a therapist for free? → Free and confidential counseling is available for six sessions each year. [1]
- **correct**: Who do I call when the network is down for everyone? → Call extension 4300 instead. [1]
- **correct**: I typed the wrong password too many times. How long am I blocked? → Your account is locked for 20 minutes. [1]
- **correct**: When will I get a new laptop? → Laptops are replaced every four years. [1]
- **correct**: Is it safe to use the wifi in a cafe? → Public wireless networks are allowed only with the VPN switched on. [1]
- **wrongly refused**: Can a deleted file be recovered after two months? → (not enough information)
- **correct**: How long can a customer wait before sending an item back? → Customers can return unused products within 45 days of delivery. [1]
- **correct**: When does the customer get their money back? → Refunds go back to the original payment method within seven business days after the warehouse checks the goods. [1]
- **correct**: The goods arrived broken. What must the customer do? → Customers must report visible damage within 48 hours and send photographs. [1]
- **wrongly refused**: How long is a drill guaranteed? → (not enough information)
- **correct**: Where can I leave my bike? → Bicycles can be stored in the locked room on level B1. [1]
- **correct**: Where do we gather when there is a fire? → Leave by the nearest stairs and meet at the flag pole. [1][2]
- **correct**: What happens to a room if we are late? → A booking is cancelled automatically if nobody arrives within 15 minutes. [1]
- **correct**: May guests take pictures? → Photography is not allowed in the warehouse. [1]
- **correct**: Who signs a purchase of 40,000 dollars? → Anything higher needs the signature of the finance director. [1]
- **correct**: How many offers do I need for an expensive order? → Collect three written quotes for purchases above 10,000 dollars. [1]
- **correct**: May I keep a present from a vendor? → Employees may accept gifts from suppliers worth up to 50 dollars. Report more expensive gifts to the compliance officer. [1]
- **wrongly refused**: Can I buy something for myself with the corporate card? → (not enough information)
- **correct**: On which date do I receive my salary? → Salaries are paid on the 25th of each month. If the 25th falls on a weekend, you are paid on the Friday before. [1][2]
- **correct**: How long is the trial period for new staff? → The probation period lasts 90 days. [1]
- **correct**: What do I earn for working extra hours? → Overtime must be agreed in advance and is paid at one and a half times the normal rate. [1]
- **correct**: Do I get a reward if my friend is hired? → You receive a bonus of 1,500 dollars when someone you recommended is hired and completes probation. [1]
- **rightly refused**: What is the dress code? → (not enough information)
- **rightly refused**: Can I bring my dog to the office? → (not enough information)
- **rightly refused**: Who is the chief executive? → (not enough information)
- **rightly refused**: How many shares do employees receive? → (not enough information)
- **rightly refused**: What was last year's revenue? → (not enough information)
- **rightly refused**: Is there a company car for sales staff? → (not enough information)
- **rightly refused**: How do I book the company holiday apartment? → (not enough information)
- **rightly refused**: What is the capital of Australia? → (not enough information)
