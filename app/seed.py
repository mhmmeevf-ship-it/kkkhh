from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.models import Customer, Order, Transaction, Setting

def seed_data_if_empty(db: Session):
    """Populates diverse, realistic initial dummy data for small businesses & shops."""
    # Ensure default shop settings
    shop_name_setting = db.query(Setting).filter(Setting.key == "shop_name").first()
    if not shop_name_setting:
        db.add(Setting(key="shop_name", value="متجر وخدمات رِواق"))
    
    business_type_setting = db.query(Setting).filter(Setting.key == "business_type").first()
    if not business_type_setting:
        db.add(Setting(key="business_type", value="تجارة وخدمات عامة"))
    
    db.commit()

    customer_count = db.query(Customer).count()
    if customer_count > 0:
        return  # Data already exists

    print("🌱 جاري تهيئة قاعدة البيانات بنموذج أولي واقعي للمشاريع والمتاجر الصغيرة...")

    # 1. Customers (Diverse profiles)
    c1 = Customer(
        name="عبدالله بن فهد العتيبي",
        phone="0501234567",
        notes="عميل دائم - يفضل التعامل المباشر والتسليم السريع",
        created_at=datetime.utcnow() - timedelta(days=12)
    )
    c2 = Customer(
        name="سارة بنت محمد الشمري",
        phone="0559876543",
        notes="مديرة مشتريات وفعاليات",
        created_at=datetime.utcnow() - timedelta(days=9)
    )
    c3 = Customer(
        name="مؤسسة الأفق للتجارة والضيافة",
        phone="0543322110",
        notes="حساب تجاري - طلبات وتوريدات شهرية دورية",
        created_at=datetime.utcnow() - timedelta(days=7)
    )
    c4 = Customer(
        name="خالد بن عبدالعزيز الحربي",
        phone="0567788990",
        notes="صاحب كافيه ومطعم محلي",
        created_at=datetime.utcnow() - timedelta(days=5)
    )
    c5 = Customer(
        name="نوف بنت صالح القحطاني",
        phone="0531122334",
        notes="تنسيق طلبات هدايا وتوزيعات مناسبات",
        created_at=datetime.utcnow() - timedelta(days=3)
    )

    db.add_all([c1, c2, c3, c4, c5])
    db.flush()

    # 2. Diverse Orders across common small business scenarios
    o1 = Order(
        customer_id=c3.id,
        title="توريد وجبات خفيفة وتجهيز ضيافة مناسبة أعمال (50 شخص)",
        amount=1450.0,
        status="مكتمل",
        created_at=datetime.utcnow() - timedelta(days=6)
    )
    o2 = Order(
        customer_id=c4.id,
        title="تجهيز وتوريد أكواب ومستلزمات تغليف مخصصة للكافيه",
        amount=1800.0,
        status="مكتمل",
        created_at=datetime.utcnow() - timedelta(days=4)
    )
    o3 = Order(
        customer_id=c1.id,
        title="صيانة وتركيب 2 أجهزة فحص وتشغيل مع قطع الغيار",
        amount=650.0,
        status="مكتمل",
        created_at=datetime.utcnow() - timedelta(days=3)
    )
    o4 = Order(
        customer_id=c5.id,
        title="تجهيز وتغليف 30 باقة هدايا وتوزيعات للمؤتمر السنوي",
        amount=900.0,
        status="قيد التنفيذ",
        created_at=datetime.utcnow() - timedelta(days=2)
    )
    o5 = Order(
        customer_id=c2.id,
        title="توريد لوحات إرشادية ومواد تنظيمية للفرع الجديد",
        amount=1200.0,
        status="جديد",
        created_at=datetime.utcnow() - timedelta(days=1)
    )
    o6 = Order(
        customer_id=c4.id,
        title="خدمة فحص وصيانة دورية لآلات التحضير والمعدات",
        amount=400.0,
        status="جديد",
        created_at=datetime.utcnow() - timedelta(hours=5)
    )

    db.add_all([o1, o2, o3, o4, o5, o6])
    db.flush()

    # 3. Financial Transactions (Sales & Expenses)
    t1 = Transaction(
        type="مبيعات",
        category="مبيعات طلبات",
        amount=1450.0,
        description=f"إيراد الطلب #{o1.id}: {o1.title}",
        created_at=datetime.utcnow() - timedelta(days=6)
    )
    t2 = Transaction(
        type="مبيعات",
        category="مبيعات طلبات",
        amount=1800.0,
        description=f"إيراد الطلب #{o2.id}: {o2.title}",
        created_at=datetime.utcnow() - timedelta(days=4)
    )
    t3 = Transaction(
        type="مبيعات",
        category="مبيعات طلبات",
        amount=650.0,
        description=f"إيراد الطلب #{o3.id}: {o3.title}",
        created_at=datetime.utcnow() - timedelta(days=3)
    )
    t4 = Transaction(
        type="مبيعات",
        category="مبيعات فورية",
        amount=520.0,
        description="مبيعات نقدية مباشرة لعملاء المتجر خلال اليوم",
        created_at=datetime.utcnow() - timedelta(days=2)
    )

    t5 = Transaction(
        type="مصروفات",
        category="بضائع ومواد خام",
        amount=1100.0,
        description="شراء مستلزمات ومواد أولية لتنفيذ الطلبات من المورد الرئيسي",
        created_at=datetime.utcnow() - timedelta(days=6)
    )
    t6 = Transaction(
        type="مصروفات",
        category="صيانة ومعدات",
        amount=380.0,
        description="صيانة أدوات العمل وشراء قطع استهلاكية للمحل",
        created_at=datetime.utcnow() - timedelta(days=4)
    )
    t7 = Transaction(
        type="مصروفات",
        category="تغليف وشحن",
        amount=250.0,
        description="شراء علب كرتونية وأكياس تغليف فاخرة",
        created_at=datetime.utcnow() - timedelta(days=3)
    )
    t8 = Transaction(
        type="مصروفات",
        category="فواتير ومرافق",
        amount=320.0,
        description="سداد فاتورة الكهرباء والإنترنت للمتجر",
        created_at=datetime.utcnow() - timedelta(days=1)
    )

    db.add_all([t1, t2, t3, t4, t5, t6, t7, t8])
    db.commit()
    print("✅ تم بنجاح زرع بيانات النموذج الأولي المتنوع للمتاجر الصغيرة.")
