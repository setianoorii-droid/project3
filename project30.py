import pandas as pd    #برای کار با دادها
import sqlite3   #برای مدیریت دیتابیس
import matplotlib.pyplot as plt   #برای رسم نمودار


class DataCleaner:   #متود پاکسازی دادها

    def __init__(self, orders_file, users_file):     #سازنده کلاس
        self.orders_file = orders_file    #orders ذخیره فایل
        self.users_file = users_file   #users  ذخیره فایل

    def load_data(self):      #csv خواندن فایل
        orders = pd.read_csv(self.orders_file)   #orders خواندن فایل
        users = pd.read_csv(self.users_file)  #users خواندن فایل
        return orders, users

    def clean_orders(self, orders):    #پاکسازی دادهای سفارشات

        before = len(orders)  #تعداد رکورد قبل از پاکسازی

        orders = orders.drop_duplicates()     #حذف کردن رکورد تکراری

        duplicates_removed = before - len(orders)     #تعداد رکورد های حذف شده

        orders = orders.dropna()    #حذف سطرهایی ک مقدار خالی دارند

        orders["order_date"] = pd.to_datetime(
            orders["order_date"],
            errors="coerce"
        )               #datetime  تبدیل تاریخ ها ب فرمت

        orders = orders.dropna()      #حذف تاریخ هایی که چرت هستن

        orders = orders[orders["price"] > 0]         #حذف قیمت های منفی
        orders = orders[orders["quantity"] > 0]    #حذف تعداد منفی

        return orders, duplicates_removed    #داده های تمیز برگردونده میشوند

    def clean_users(self, users):    #پاکسازی دادهای کاربران

        users = users.drop_duplicates()     #حذف کردن رکورد تکراری

        users = users.dropna()   #حذف سطرهایی با مقدار خالی

        users["signup_date"] = pd.to_datetime(
            users["signup_date"],
            errors="coerce"
        )        #datetime    تاتبدیل تاریخ ثبتنام به فرمت

        users = users.dropna()     #حذف تاریخ های چرت

        return users


class DatabaseManager:        #کلاس مدیریت دیتابیس

    def __init__(self, db_name):   #سازنده کلاس برای اتصال ب دیتابیس 
        self.conn = sqlite3.connect(db_name)    #sqlite اتصال ب دیتابیس

    def save_data(self, orders, users):  #میگیرد ودر دیتابیس ذخیره میکنه dataframe  دوتا

        orders.to_sql(
            "orders",
            self.conn,
            if_exists="replace",
            index=False
        )       #ساخته و ب دیتابیس اتصال شود orders جدول  .sql برای ذخیره دیتافریم در 
                     #اگر جدول قبلا ساخته بود حذف و دوباره میسازه و شماره ردیف ذخیره نمیشود
        users.to_sql(
            "users",
            self.conn,
            if_exists="replace",
            index=False
        )   #همان کارها اما برای جدول کاربران

    def get_connection(self):    #برگرداندن اتصال دیتابیس
        return self.conn      #برگرداندن اتصال فعلی دیتابیس

    def close(self):   #بستن اتصال دیتابیس
        self.conn.close() #sql قطع کردن ارتباط با


class SalesAnalyzer:      #کلاس رسم نمودار

    def __init__(self, conn):   #سازنده کلاس
        self.conn = conn   #ذخیره اتصال دیتابیس در کلاس

    def sales_by_category(self):  #فروش دستهبندی های محصول

        query = """
        SELECT category,
               SUM(quantity * price) AS total_sales
        FROM orders
        GROUP BY category
        """       #دسته بندی رو میگیره فروش کل رو حساب میکنه میریزه توی ستونی ک اسم مستعار دادیم از جدول سفارشات
        #طبق دسته بندی گروه بندی میکنه

        df = pd.read_sql(query, self.conn)  #نتیجه رو داخل دیتافریم ذخیره میکنه

        plt.figure(figsize=(8, 5))   #ساخت صفحه نمودار
        plt.bar(df["category"], df["total_sales"])     #نمودار میله ای هر دسته چقد فروش کل داشته
        plt.title("Sales By Category")  #عنوان نمودار
        plt.xlabel("Category")  #عنوان محور افقی
        plt.ylabel("Sales")    #عنوار محور عمودی
        plt.tight_layout()  #تنظیم فاصله اجزای نمودار
        plt.savefig("sales_by_category.png")  #ذخیره نمودار ب صورت عکس
        plt.show()  #نمایش نمودار

    def monthly_sales(self):   #تحلیل روند فروش ماهانه

        query = """
        SELECT strftime('%Y-%m', order_date) AS month,
               SUM(quantity * price) AS total_sales
        FROM orders
        GROUP BY month
        ORDER BY month
        """         #تاریخ رو به شکل ماه و سال میلادی تبدیل و فروش کل حساب میشه میریزه توی ستونی ک اسم مستعار دادیم
        #دادها رو بر اساس ماه گروهبندی و از کمترین ب بیشترین مرتب میکنه

        df = pd.read_sql(query, self.conn)  #نتیجه رو داخل دیتافریم ذخیره میکنه

        plt.figure(figsize=(10, 5))   #ساخت صفحه نمودار
        plt.plot(df["month"], df["total_sales"])  #نمودار خطی برای تغییر فروش در طول ماها
        plt.title("Monthly Sales Trend") #عنوان نمودار
        plt.xlabel("Month")  #عنوان محور افقی
        plt.ylabel("Sales") #عنوان محور عمودی
        plt.xticks(rotation=45)  #نوشته های محور افقی 45 درجه بچرخه
        plt.tight_layout()  #تنظیم فاصله اجزای نمودار
        plt.savefig("monthly_sales.png")  #ذخیره نمودار ب صورت عکس
        plt.show()  #نمایش نمودار

    def top_products(self): #پیدا کردن 5 محصول پر فروش

        query = """
        SELECT product,
               SUM(quantity) AS total_quantity
        FROM orders
        GROUP BY product
        ORDER BY total_quantity DESC
        LIMIT 5
        """   #ستون محصولات رو انتخاب و مقدار ستونی ک گفتیم رو جمع میزنه و داخل ستونی ک اسم مستعار دادیم میریزه
        #داده ها بر اساس محصول گروهبندی و نتیجه ب صورت نزولی مرتب  و پنج داده اول نمایش داده

        df = pd.read_sql(query, self.conn)   #نتیجه در دیتافریم ذخیره میشه

        plt.figure(figsize=(8, 5))  #ساخت صفحه نمودار
        plt.barh(
            df["product"],
            df["total_quantity"]
        )   #نمودار میله ای افقی برای میزان فروش هر محصول
        plt.title("Top 5 Products")   #عنوان نمودار
        plt.tight_layout() #تنظیم فاصله اجزای نمودار
        plt.savefig("top_products.png") #ذخیره نمودار ب صورت عکس
        plt.show() #نمایش نمودار

    def sales_by_city(self):  #تحلیل فروش شهرها

        query = """
        SELECT city,
               SUM(quantity * price) AS total_sales
        FROM orders
        GROUP BY city
        ORDER BY total_sales DESC
        """    #شهرهارو انتخاب و فروش کل رو جمع و میریزه داخل ستونی ک اسم مستعار دادیم از جدول سفارشات
        #طبق شهرها گروهبندی و مرتب میشه  مقدار فروش ب صورت نزولی

        df = pd.read_sql(query, self.conn) #نتیجه در دیتافریم ذخیره میشه

        plt.figure(figsize=(8, 8)) #ساخت صفحه نمودار
        plt.pie(
            df["total_sales"],
            labels=df["city"],
            autopct="%1.1f%%"
        ) #نمودار دایره ای  برای نشان دادن سهم هر شهر
        plt.title("Sales By City") #عنوان نمودار
        plt.savefig("sales_by_city.png")  #ذخیره نمودار ب صورت عکس
        plt.show() #نمایش نمودار

    def price_distribution(self):   #بررسی توزیع قیمتها

        query = """
        SELECT price
        FROM orders
        """   #انتخاب میشه قیمتها از جدول سفارشات

        df = pd.read_sql(query, self.conn)  #نتیجه در دیتافریم ذخیره میشه

        plt.figure(figsize=(8, 5)) #ساخت صفحه نمودار
        plt.hist(
            df["price"],
            bins=20
        )  #نمودار هیستوگرام برای توزیع قیمت ها در 20 بازه

        plt.title("Price Distribution") #عنوان نمودار
        plt.xlabel("Price") #عنوان محور افقی
        plt.ylabel("Frequency")  #عنوان محور عمودی
        plt.tight_layout()  #تنظیم فاصله اجزای نمودار
        plt.savefig("price_distribution.png") #ذخیره نمودار ب صورت عکس
        plt.show() #نمایش نمودار

    def orders_per_customer(self): #تعداد سفارشهای هر مشتری

        query = """
        SELECT customer_id,
               COUNT(order_id) AS total_orders
        FROM orders
        GROUP BY customer_id
        ORDER BY total_orders DESC
        """  #کاستمرایدی انتخاب و تعداد سفارش ها حساب و در ستونی ک اسم مستعار دادیم میریزه از جدول سفارشات
        #بر اساس مشتری گروهبندی و تعداد سفارش ها ب صورت نزولی مرتب میشه

        df = pd.read_sql(query, self.conn)  #نتیجه در دیتافریم ذخیره میشه

        plt.figure(figsize=(12, 5))  #ساخت صفحه نمودار
        plt.bar(
            df["customer_id"].astype(str),
            df["total_orders"]
        )  #نمودار میله ای عمودی برای هر کاستمرایدی ک چند سفارش داشته

        plt.title("Orders Per Customer") #عنوان نمودار
        plt.xlabel("Customer ID") #عنوان محور افقی
        plt.ylabel("Orders") #عنوان محور عمودی
        plt.xticks(rotation=90) #نوشته های محورافقی 90 درجه بچرخان
        plt.tight_layout() #تنظیم فاصله اجزای نمودار
        plt.savefig("orders_per_customer.png") #ذخیره نمودار ب صورت عکس
        plt.show() #نمایش نمودار

    def customer_behavior(self):  #رفتار خرید مشتری قبل و بعد ثبتنام

        query = """
        SELECT
        CASE
            WHEN o.order_date < u.signup_date
            THEN 'Before Signup'
            ELSE 'After Signup'
        END AS status,
        COUNT(*) AS total_orders
        FROM orders o
        JOIN users u
        ON o.customer_id = u.user_id
        GROUP BY status
        """  #اگر تاریخ سفارش قبل از ثبتنام کاربر باشه یا کوچکتر باشه اون جمله رو نمایش میده در غیر این صورت
        #جمله بعدی رو نمایش میده میریزه داخل ستون اسم مستعار تعداد رکورد ها شمردهاز جدوا سفارشات بعد جوین میده
        #با جدوا کاربرا و هر سفارش به کاربر مربوط ب ان وصل میشه که جدولهای مربوط جدول کاربرا ستون کاستمرایدی با جدول
        #کاربرا ستون یوزرایدی بر اساس وضعیت داده ها گروه بندی میشن یعنی قبل از ثبتنام و بعد از ثبنام 

        df = pd.read_sql(query, self.conn) #نتیجه ها در دیتافریم ذخیره میشن

        plt.figure(figsize=(6, 5)) #ساخت صفحه نمودار
        plt.bar(
            df["status"],
            df["total_orders"]
        )  #نمودار میله ای عمودی برای مقایسه دادهای عددی چند سفارش بعد از ثبتنام و قبل از ثبتنام

        plt.title("Customer Behavior") #عنوان نمودار
        plt.xlabel("Status") #عنوان محور افقی
        plt.ylabel("Orders") #عنوان محور عمودی
        plt.tight_layout() #تنظیم فاصله اجزای نمودار
        plt.savefig("customer_behavior.png") #ذخیره نمودار ب صورت عکس
        plt.show() #نمایش نمودار


def main(): #تابع اصلی

    cleaner = DataCleaner(
        "orders.csv",
        "users.csv"
    )   #اماده سازی داده ها

    orders, users = cleaner.load_data() #خواندن دادها از فایل و برگرداندن دو دیتافریم

    print("Orders ghabl az tamizi:", len(orders)) #این جمله برای تعداد سفارشات قبل از پاکسازی
    print("Users ghabl az tamizi :", len(users)) #برای تعداد کاربرا قبل از پاکسازی

    orders, duplicates = cleaner.clean_orders(
        orders
    )  #داده های سفارشات تمیز میشه  مثل حذف دادهای تکراری و اصلاح دادهای خراب

    users = cleaner.clean_users(
        users
    ) #دادهای کاربران تمیز میشه مصل حذف مقدارهای ناقص یا اشتباه

    print("Duplicate Rows Removed:", duplicates) #تعداد حذف ردیف های تکراری

    print("Orders bad az tamizi:", len(orders)) #تعداد کاربران بعد از تمیزی
    print("Users bad  az tamizi :", len(users)) #تعداد کاربران بعد از تمیزی

    db = DatabaseManager("Sales.db") #یک دیتابیس ساخته میشه ب اسم sales

    db.save_data(
        orders,
        users
    ) #داده های تمیز داخل دیتابیس ذخیره میشن

    analyzer = SalesAnalyzer(
        db.get_connection()
    ) #یک کلاس تحلیل داده میسازیم و ب دیتابیس متصل میکنیم

    analyzer.sales_by_category()  #فروش بر اساس
    analyzer.monthly_sales() #فروش ماهانه
    analyzer.top_products() #پرفروشترین محصولات
    analyzer.sales_by_city() #فروش شهرا
    analyzer.price_distribution() #توزیع قیمت
    analyzer.orders_per_customer() #تعداد سفارش هر مشتری
    analyzer.customer_behavior()    #رفتار مشتری

    db.close()  #قطع اتصال ب دیتابیس

    print("Project tamam🎀") #پروژه تمام


if __name__ == "__main__":
    main()  #فایل مستقیم اجرا شود این تابع اجرا میشود