## QabiFly — Complete Features List

---

## 1. Authentication System

```
Kaise kaam karta hai:
User apna phone number daalta hai
→ OTP aata hai SMS pe (Fast2SMS)
→ OTP verify karo → Login ho gao

Ya email + password se login karo

Guest login bhi hai — bina 
account ke browse kar sakte ho

Shopkeeper ke liye alag login:
Shop ID + Phone + OTP

Admin ke liye:
Phone + OTP + Biometric (3 layer)
```

---

## 2. Multi-Role User System

```
5 types ke users hain:

🛒 BUYER
   → Shopping karta hai
   → Orders deta hai
   → Udhaar le sakta hai

🏪 SHOPKEEPER  
   → Apni dukan manage karta hai
   → Orders receive karta hai
   → Earnings dekhta hai

🚴 DELIVERY BOY
   → Orders deliver karta hai
   → Location track hoti hai
   → Earnings milti hai

👨‍💼 ADMIN
   → Poora platform control
   → Shops approve karta hai
   → Sab dekh sakta hai

👤 GUEST
   → Bina login browse karo
   → Cart mein add kar sakte ho
   → Order ke liye login karna padega
```

---

## 3. Shop System

```
Kaise kaam karta hai:
Dukandaar apni shop register karta hai
→ Shop ka naam, address, category
→ 2 Layer verification hoti hai:
   Layer 1: Owner name verify
   Layer 2: Admin approve karta hai
→ Verify hone ke baad shop live

25+ shop types support karta hai:
General Store, Medical, Mobile,
Restaurant, Dairy, Agriculture,
Hardware, Electronics, aur bahut
zyada...

Nearby shops:
2km radius mein jo shops hain
wo dikhti hain buyer ko
```

---

## 4. Product System

```
Kaise kaam karta hai:
Shopkeeper products add karta hai:
→ Photo, naam, price, stock
→ Category select karo
→ Discount set karo
→ Product live ho gaya

Buyer dekhta hai:
→ Categories browse karo
→ Search karo
→ Filter karo price se
→ Reviews padho
→ Cart mein add karo

Features:
✅ Multiple images
✅ Colors aur sizes
✅ Stock tracking
✅ Low stock alert
✅ Featured products
✅ Discount percentage
```

---

## 5. Cart System

```
Kaise kaam karta hai:
Buyer product dekhta hai
→ "Add to Cart" click karo
→ Quantity badha sakte ho
→ Remove kar sakte ho

Important rule:
Ek baar mein sirf EK shop
ka saman cart mein aa sakta hai

Agar doosri shop ka product
add karo → warning aata hai:
"Pehle wala cart clear karein?"

Cart mein dikhta hai:
→ Har item ki price
→ Subtotal
→ Delivery charge
→ Total amount
```

---

## 6. Order System

```
Kaise kaam karta hai:

Buyer:
Cart → Checkout → 
Address select karo →
Payment method choose karo →
Order place karo ✅

Order lifecycle:
PENDING → CONFIRMED → 
PREPARING → READY → 
PICKED → DELIVERED

Buyer track kar sakta hai:
Har step pe notification aata hai

Shopkeeper:
New order alert aata hai
→ Accept karo
→ Prepare karo
→ Mark ready
→ Delivery boy assign ho jata hai

Cancel bhi kar sakte ho
agar PENDING ya CONFIRMED hai
```

---

## 7. Payment System

```
4 tarike se payment:

💵 Cash on Delivery (COD)
   → Delivery pe cash do

💳 UPI / Online
   → Razorpay se
   → Google Pay, PhonePe, etc

👛 Wallet
   → QabiFly wallet se pay karo

📒 Udhaar (Credit)
   → Abhi lo, baad mein do
   → Limit: ₹20,000

📆 EMI
   → Bade orders ke liye
   → 3-24 months

Payment Split automatic hota hai:
→ Shopkeeper: 92%
→ Platform: 5%
→ Delivery Boy: 3%
```

---

## 8. Wallet System

```
Kaise kaam karta hai:
Har user ka ek wallet hota hai

Top Up:
UPI se paise daalo wallet mein

Withdraw:
UPI ID pe paise nikalo

Transactions:
Har transaction ka record
Credit/Debit clearly dikhta hai

Delivery boy ka wallet:
Har delivery ke baad automatically
3% credit hota hai wallet mein

Shopkeeper wallet:
Order complete hone ke baad
92% amount wallet mein aata hai

Stats:
→ Today earned
→ Month earned
→ Total earned
→ Pending balance
```

---

## 9. Digital Khata — Udhaar System

```
Kaise kaam karta hai:
Yeh QabiFly ka UNIQUE feature hai

Buyer:
→ "Udhaar" select karo order mein
→ Dukandaar se credit milta hai
→ Limit: ₹20,000
→ Due date set hoti hai

Shopkeeper:
→ Kaun kitna udhaar mein hai
→ Overdue list
→ Payment history

Sunday Collection:
→ Delivery boy Sunday ko
   udhaar collect karta hai
→ Ghar ghar jaata hai
→ Collection record hota hai

Admin:
→ Poore area ka udhaar dekho
→ Overdue mark karo
→ Analytics dekho

Reminder system:
Due date pe notification
aata hai automatically
```

---

## 10. IoT Weather System

```
Kaise kaam karta hai:
ESP32 sensor Reoti mein lagega
→ Temperature, Humidity
→ Rainfall, Soil Moisture
→ Wind Speed, UV Index
→ Data real-time backend pe aata hai

Farmers ke liye:
→ Current weather dekho
→ 3 din ka forecast
→ Crop advice milti hai
→ Rain alerts aate hain

Example advice:
"Kal baarish hogi — 
 aaj hi fasal kaato"
"Soil moisture kam hai —
 sinchai karo"

Farmer field report:
→ Kisan khud report de sakta hai
→ Pest observed, Harvest ready
→ Community data

IoT Nodes status:
→ Kitne sensors active hain
→ Last update kab hua
```

---

## 11. Custom GIS Map System

```
Kaise kaam karta hai:
Reoti ka apna custom map
(Google Maps pe depend nahi)

Drone se map banaya jayega:
→ Har gali, mohalla
→ Landmarks — school, masjid,
  hospital, bazaar
→ Weather zones
→ Delivery zones

Live delivery tracking:
→ Delivery boy ki location
   real-time map pe dikhti hai
→ Buyer track kar sakta hai
→ Admin sab dekh sakta hai

Weather zones:
→ Map pe color-coded zones
→ Kahan baarish ho rahi hai
→ Kahan temperature zyada hai

Map features:
→ Landmarks add karo
→ Routes dikhao
→ Delivery areas mark karo
```

---

## 12. Video & Media System

```
Kaise kaam karta hai:
Educational videos platform ke andar

Categories:
→ Kheti (Agriculture)
→ Business tips
→ Platform tutorial
→ Local news
→ Government schemes

YouTube Integration:
→ YouTube videos fetch hote hain
→ Platform ke andar play hote hain
→ Offline save kar sakte ho

Farmers ke liye:
→ Crop videos
→ Weather videos
→ Market price videos

Admin:
→ Videos add karo
→ Categories manage karo
→ Featured videos set karo
```

---

## 13. KYC System

```
Kaise kaam karta hai:
Payments ke liye KYC zaruri hai

User submit karta hai:
→ Aadhaar number + photo
→ PAN card number + photo
→ Bank account details
→ UPI ID
→ Selfie

Verification:
→ Admin review karta hai
→ Approve ya Reject
→ Verified badge milta hai

Kyun zaruri hai:
→ Wallet withdraw ke liye
→ Large payments ke liye
→ Shopkeeper registration ke liye
→ RBI compliance ke liye
```

---

## 14. EMI System

```
Kaise kaam karta hai:
Bade orders ke liye EMI

Buyer:
→ ₹2000+ ka order karo
→ EMI option select karo
→ 3 se 24 months choose karo
→ Monthly installment fix ho jata hai

Example:
Order: ₹6000
EMI: 3 months
Monthly: ₹2000/month

Payment:
→ Har mahine reminder aata hai
→ Wallet se auto-deduct
→ Ya manually pay karo

Eligibility check:
→ Credit history dekhi jaati hai
→ Udhaar limit check hoti hai
→ KYC verified hona chahiye

Admin:
→ EMI defaulters list
→ Monthly summary
→ Recovery tracking
```

---

## 15. Delivery Boy System

```
Kaise kaam karta hai:
Order ready hota hai shop pe
→ Nearest available delivery boy
   automatically assign hota hai
→ Delivery boy ko notification aata hai
→ Accept karo → Pick up karo
→ Delivery OTP verify karo
→ Mark delivered ✅

Location tracking:
→ Delivery boy ki GPS location
   har minute update hoti hai
→ Buyer real-time track kar sakta hai
→ Admin map pe sab dekh sakta hai

OTP system:
→ Order deliver karte waqt
   buyer ka OTP maango
→ OTP verify hone pe
   order complete hota hai
→ Fraud nahi ho sakta

Earnings:
→ Har delivery pe 3% wallet mein
→ Sunday pe udhaar collection
   ke liye extra earning
→ Monthly statement

Stats:
→ Total deliveries
→ Success rate
→ Rating
→ Today/week earnings
```

---

## 16. Smart Notification System

```
Kaise kaam karta hai:
Platform ke andar notifications

Types:
📦 Order updates
💰 Payment received
🚴 Delivery update
🌧️ Weather alert
📒 Udhaar reminder
💬 Chat message
📢 Admin broadcast

Admin broadcast:
→ Poore platform pe
   ek message bhej sako
→ Ya specific role ko
   (sirf buyers / sirf shops)

Priority levels:
→ Normal
→ High
→ Urgent

Unread count:
→ Bell icon pe count dikhta hai
→ Mark all read option
```

---

## 17. Coupon & Discount System

```
Kaise kaam karta hai:
Admin coupons banata hai

Types:
→ Percentage off (20% off)
→ Fixed amount (₹50 off)
→ Free delivery
→ First order discount

Rules set kar sakte ho:
→ Minimum order amount
→ Maximum discount cap
→ Expiry date
→ Max uses total
→ Max uses per user

Apply kaise hota hai:
→ Cart mein coupon code daalo
→ Validate hota hai
→ Discount apply hota hai
→ Order place karo

Usage tracking:
→ Kitni baar use hua
→ Kitna discount gaya
→ Per user usage
```

---

## 18. Chat Support System

```
Kaise kaam karta hai:
Buyer ko koi problem hai
→ Chat support open karo

Channels:
→ AI Chat (automatic responses)
→ Human Agent se baat karo
→ Phone call request
→ WhatsApp

AI Chat:
→ Common questions
   automatically answer hote hain
→ Order status puchho
→ Return/refund guide karo

Human agent:
→ Complex issues ke liye
→ Admin assign karta hai
→ Agent reply karta hai

Feedback:
→ Chat khatam pe rating do
→ 1-5 stars
→ Comment bhi de sakte ho

Admin panel:
→ Sab pending chats dekho
→ Agent ko assign karo
→ Analytics dekho
```

---

## 19. Search & Recommendations

```
Search kaise kaam karta hai:
Search bar mein type karo
→ Real-time suggestions aate hain
→ Products + Shops dono
→ Trending searches dikhti hain

Search results:
→ Products tab
→ Shops tab
→ Filter karo

Recommendations:
→ Personalized:
   Aapki history dekh ke
   suggest karta hai

→ Similar products:
   Is product jaisa aur kya hai

→ Frequently bought together:
   Log aksar saath kya lete hain

→ Trending:
   Aaj kya popular hai

→ Category based:
   Is category mein aur kya hai
```

---

## 20. Admin Registration System

```
Kaise kaam karta hai:
Koi QabiFly ka admin banana chahta hai

Process:
→ Apply karo
→ Online test do
   (Platform knowledge test)
→ Test pass karo
→ Interview schedule hota hai
→ Interview clear karo
→ Approved → Admin ban gao

Steps:
1. Application submit
2. Test score submit
3. Interview schedule
4. Approve/Reject

Kyun ye system:
→ Random log admin na ban jayein
→ Quality control
→ Trained admins
```

---

## 21. Medical — Coming Soon

```
Kya hoga jab launch hoga:

🏥 Medical Store:
→ Online dawai order karo
→ Prescription upload karo
→ Home delivery

👨‍⚕️ Doctor Appointment:
→ Local doctors se appointment
→ Video consultation
→ Prescription digital

5-Layer Verification:
Medical stores ke liye
strict verification hogi

ETA: Q3 2026
```

---

## 22. Education — Coming Soon

```
Kya hoga jab launch hoga:

📚 Live Classes:
→ Online tuition
→ Local teachers
→ Recorded lectures

📖 Courses:
→ Skill development
→ Agriculture courses
→ Business courses

🎓 Certificates:
→ Course complete pe
   certificate milega

ETA: Q4 2026
```

---

## Complete Feature Count

```
✅ Live Features: 20
🔜 Coming Soon:   2

Modules:
→ Authentication      ✅
→ Multi-Role Users    ✅
→ Shop System         ✅
→ Product System      ✅
→ Cart                ✅
→ Wishlist            ✅
→ Orders              ✅
→ Payments            ✅
→ Wallet              ✅
→ Udhaar/Khata        ✅
→ IoT Weather         ✅
→ GIS Map             ✅
→ Videos              ✅
→ KYC                 ✅
→ EMI                 ✅
→ Delivery System     ✅
→ Notifications       ✅
→ Coupons             ✅
→ Chat Support        ✅
→ Search + Reco       ✅
→ Admin Registration  ✅
→ Medical             🔜
→ Education           🔜

Total APIs: 200+ endpoints
Platform: QabiFly
Company: ZEAIPC
Brand: QalbConverfy
Location: Reoti, Ballia, UP
```

---

**Poora platform bahut powerful hai — ab deploy karte hain!** 💪🚀


Yeh raha tumhara **Technical Setup Checklist**, ek-ek karke tick mark (`[ ]` se `[x]`) karte jayenge:

---

### 🏗️ 1. Infrastructure & DevOps (The Base)

* [ ] **Cloud Server Allocation:** VPS ya Cloud VM (AWS/Google Cloud/Oracle) ready karna.
* [ ] **Domain & DNS Routing:** `qalbconverfy.in` ke saare subdomains (api., accounts., admin., map.) ko Cloudflare/DNS mein point karna.
* [ ] **Docker Network Setup:** Poore system ke liye ek global `docker-compose.yml` aur internal custom network banana taaki containers securely aapas mein baat kar sakein.
* [ ] **Reverse Proxy & SSL:** Nginx (ya Traefik) configure karna taaki har microservice ko uske subdomain par route kiya ja sake aur free HTTPS (SSL) lag jaye.
* [ ] **AI Dev Environment:** GitHub repo banana aur VS Code ke andar GitHub Copilot / Google AI Studio ko project context ke sath link karna taaki code generation super fast ho.

### 🗄️ 2. Databases & Memory (The Storage)

* [ ] **PostgreSQL Container:** Core e-commerce, Wallet aur Udhaar data ke liye relational database setup karna.
* [ ] **MongoDB / InfluxDB Container:** IoT weather sensors aur unstructured data ko handle karne ke liye NoSQL database lagana.
* [ ] **Redis Cache Container:** OTP validation, user sessions, aur Celery task queues ko super-fast memory dene ke liye Redis start karna.
* [ ] **Database Backups:** Production ke liye automated daily cron job set karna jo in teeno databases ka backup le.

### 🛡️ 3. Identity & Security (The Gatekeeper)

* [ ] **Ory Hydra / Identity Provider Setup:** `accounts.qalbconverfy.in` par SSO (Single Sign-On) server khada karna.
* [ ] **OAuth2 & JWT Configuration:** Access tokens aur refresh tokens ki security keys generate karna.
* [ ] **SMS Integration:** Fast2SMS API ko identity server ke sath link karna taaki login OTPs jaa sakein.
* [ ] **Role-Based Access Control (RBAC):** Admin, Shopkeeper, Delivery Boy aur User ke fixed permissions set karna.

### ⚙️ 4. Microservice 1: Core Django Engine (The Main Boss)

* [ ] **Django 5 Project Initialization:** `qabifly_backend` naam se naya environment banana.
* [ ] **App Structure Setup:** Alag-alag apps create karna (e.g., `users`, `shops`, `products`, `orders`, `wallet`, `udhaar`).
* [ ] **Models & ORM:** Saare tables (database schema) ka code likhna aur PostgreSQL mein migrations push karna.
* [ ] **Django REST Framework (DRF):** APIs build karna shuru karna aur Swagger/Redoc UI generate karna.
* [ ] **Background Workers:** Celery configure karna taaki emails (Resend) aur heavy calculations background mein hon.

### 🌦️ 5. Microservice 2: FastAPI IoT Service (The Sensor Hub)

* [ ] **FastAPI Initialization:** Ek lightweight python server banana jo sirf ESP32 sensors se aane wale data ko sune.
* [ ] **Sensor Data Ingestion Pipeline:** Temperature, humidity, aur soil data ko validate karke seedha MongoDB/InfluxDB mein push karne ka logic likhna.
* [ ] **Django Sync:** FastAPI se Django ko zaroori alerts bhejne ka rasta (Webhooks ya Redis pub/sub) banana.

### 📡 6. Microservice 3: Golang Real-Time Service (The Speedster)

* [ ] **Go WebSockets Setup:** Ek naya Go server banana jo thousands of live connections handle kare.
* [ ] **Live Location API:** Delivery Boy ke app se har 5 second mein aane wale GPS coordinates ko receive aur broadcast karna.
* [ ] **Chat Support Socket:** User aur Admin/Agent ke beech real-time chat messages route karna.

### 🔌 7. External Integrations (The Third Parties)

* [ ] **Payment Gateway:** Razorpay/PhonePe API integrate karna (UPI, Cards).
* [ ] **Email Provider:** Resend ko `.env` mein daalkar transaction emails (Order confirmation, EMI reminder) set karna.
* [ ] **Storage/CDN:** AWS S3 bucket ya local MinIO server setup karna jahan products ki photos, Aadhaar/PAN ki photos aur videos upload hongi.

---

Bhai, checklist ekdum solid aur production-ready hai. Aaj ke liye humein sabse pehle **Step 1 (Infrastructure & DevOps)** ki pehli eenth rakhni padegi.

Toh kya abhi apne PC par VS Code aur terminal khol kar project ka main folder aur `docker-compose.yml` ka dhancha likhna shuru karein?
