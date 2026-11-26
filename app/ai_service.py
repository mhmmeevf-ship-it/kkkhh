import logging
from typing import Dict, Any, List
from sqlalchemy.orm import Session
from app.config import settings
from app.crud import get_dashboard_stats, get_orders, get_customers, get_shop_profile

logger = logging.getLogger(__name__)

def generate_business_summary_data(db: Session) -> Dict[str, Any]:
    """Generates structured metrics summary for the AI or fallback engine."""
    stats = get_dashboard_stats(db)
    all_orders = get_orders(db)
    customers = get_customers(db)
    shop_profile = get_shop_profile(db)

    # Sort customers by total spent
    top_customers = sorted(customers, key=lambda c: c["total_spent"], reverse=True)[:3]
    top_cust_summary = [
        f"{c['name']} (إجمالي المشتريات: {c['total_spent']} ر.س - عدد الطلبات: {c['orders_count']})"
        for c in top_customers
    ]

    recent_order_titles = [f"{o.title} ({o.amount} ر.س - {o.status})" for o in all_orders[:5]]

    return {
        "shop_profile": shop_profile,
        "stats": stats,
        "total_revenue": stats["total_revenue"],
        "total_expenses": stats["total_expenses"],
        "net_profit": stats["net_profit"],
        "total_orders": stats["total_orders"],
        "active_orders": stats["active_orders"],
        "completed_orders": stats["completed_orders"],
        "top_customers": top_cust_summary,
        "recent_orders": recent_order_titles
    }

def get_deterministic_fallback_analysis(data: Dict[str, Any], note: str = "") -> Dict[str, Any]:
    """Generates a high-quality deterministic Arabic analysis if Gemini API is offline/unavailable."""
    stats = data["stats"]
    profile = data.get("shop_profile", {"shop_name": "المتجر", "business_type": "تجارة وخدمات عامة"})
    net_profit = stats["net_profit"]
    rev = stats["total_revenue"]
    exp = stats["total_expenses"]
    active = stats["active_orders"]

    # Calculate profit margin
    profit_margin = round((net_profit / rev * 100), 1) if rev > 0 else 0

    if net_profit > 0:
        financial_health = f"يحقق نشاط «{profile['shop_name']}» ({profile['business_type']}) أداءً ربحياً إيجابياً بصافي ربح قدره {net_profit:,.2f} ر.س وهامش ربحية يقارب {profit_margin}%."
    elif net_profit == 0:
        financial_health = f"نشاط «{profile['shop_name']}» حالياً في نقطة التعادل المالي (المبيعات تعادل المصروفات تماماً)."
    else:
        financial_health = f"تنبيه مالي لـ «{profile['shop_name']}»: المصروفات الحالية تفوق الإيرادات بعجز مالي قدره {abs(net_profit):,.2f} ر.س. يتطلب ضبط التكاليف فوراً."

    # 3 deterministic smart Arabic recommendations tailored to small businesses
    rec1 = (
        f"تسريع إنجاز الطلبات النشطة: لديك حالياً {active} طلبات قيد التنفيذ أو جديدة. "
        "متابعتها وتسليمها للعملاء سيعزز التدفق النقدي الداخلي مباشرة ويحفز رضا العملاء وتكرار الشراء."
    ) if active > 0 else "تنشيط قنوات البيع: ليس لديك طلبات نشطة حالياً، أطلق عرضاً سريعاً لجذب طلبات جديدة."

    rec2 = (
        f"ترشيد بنود المصروفات التشغيلية: تم تسجيل نفقات إجمالية بقيمة {exp:,.2f} ر.س. "
        "راجع عقود الموردين ومشتريات المواد الأولية لخفض التكاليف وتحسين هامش الربح."
    )

    rec3 = (
        "برنامج ولاء لكبار العملاء: عزز الشراكة مع العملاء الأكثر إنفاقاً عبر تخصيص أولوية في التنفيذ وعروض دورية."
    )

    return {
        "ai_powered": False,
        "model_used": "المحرك الذكي الداخلي (قواعد أعمال حتمية)",
        "status_notice": note or f"تم توليد التقرير بواسطة المحرك الحسابي الداخلي لـ «خِدمة» المخصص لـ {profile['business_type']}.",
        "financial_health": financial_health,
        "recommendations": [rec1, rec2, rec3],
        "full_text": f"""### ملخص أداء المنشأة: {profile['shop_name']} ({profile['business_type']})
- **الحالة المالية:** {financial_health}
- **حركة الطلبات:** إجمالي الطلبات المسجلة {stats['total_orders']} طلب، منها {stats['active_orders']} طلبات نشطة تحتاج متابعة.
- **الإيرادات:** {rev:,.2f} ر.س مقابل مصروفات قدرها {exp:,.2f} ر.س.

### التوصيات التشغيلية الثلاث:
1. **{rec1}**
2. **{rec2}**
3. **{rec3}**"""
    }

def analyze_business_performance(db: Session) -> Dict[str, Any]:
    """Analyzes business data using google-genai SDK (gemini-2.5-flash) with graceful fallback."""
    data = generate_business_summary_data(db)
    api_key = (settings.GEMINI_API_KEY or "").strip()
    profile = data.get("shop_profile", {"shop_name": "المتجر", "business_type": "تجارة وخدمات عامة"})

    # Fallback early if API key is not configured
    if not api_key or api_key == "your_gemini_api_key_here":
        return get_deterministic_fallback_analysis(
            data,
            note="💡 تنبيه: لم يتم تعيين مفتاح GEMINI_API_KEY في ملف .env. تم تشغيل المحرك الذكي الداخلي بنجاح دون أي تعطل."
        )

    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=api_key)

        system_instruction = (
            f"أنت مستشار أعمال خبير ومحترف مخصص لتوجيه وتنمية المتاجر والمشاريع الصغيرة والمتوسطة. "
            f"أنت تقدم استشارتك الآن لصاحب المنشأة: '{profile['shop_name']}'، ونوع النشاط التجاري هو: '{profile['business_type']}'. "
            "دورك تحليل الأداء المالي والتشغيلي بدقة وتقديم بالضبط ثلاث (3) توصيات تشغيلية مرقمة ومباشرة وقابلة للتطبيق الفوري "
            "تتناسب تماماً مع طبيعة هذا النشاط التجاري. التزم باللغة العربية الفصحى الواضحة والعملية."
        )

        user_content = f"""
بيانات المنشأة الحالية ({profile['shop_name']} - نشاط: {profile['business_type']}):
- إجمالي المبيعات المحصلة: {data['total_revenue']} ريال سعودي
- إجمالي المصروفات: {data['total_expenses']} ريال سعودي
- صافي الربح: {data['net_profit']} ريال سعودي
- إجمالي الطلبات المسجلة: {data['total_orders']} طلب
- الطلبات النشطة (جديد أو قيد التنفيذ): {data['active_orders']} طلب
- قائمة أبرز العملاء: {', '.join(data['top_customers']) if data['top_customers'] else 'لا يوجد عملاء بعد'}
- عينة من أحدث الطلبات: {', '.join(data['recent_orders']) if data['recent_orders'] else 'لا توجد طلبات بعد'}

المطلوب:
1. تشخيص مركز للوضع المالي والتشغيلي للمتجر في فقرة واحدة.
2. بالضبط 3 توصيات تنفيذية عملية ومرقمة لزيادة الربحية، تحسين سرعة التنفيذ، وترشيد المصاريف.
"""

        response = client.models.generate_content(
            model=settings.GEMINI_MODEL,
            contents=user_content,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=0.3,
            )
        )

        analysis_text = response.text or ""
        if not analysis_text.strip():
            raise ValueError("رد خالي من خدمة Gemini")

        return {
            "ai_powered": True,
            "model_used": f"Google Gemini ({settings.GEMINI_MODEL})",
            "status_notice": f"✨ تم إعداد هذا التحليل بالذكاء الاصطناعي مخصصاً لنشاط ({profile['business_type']}).",
            "full_text": analysis_text
        }

    except Exception as e:
        logger.warning(f"Gemini API failure handled gracefully: {e}")
        error_msg = f"تعذر استدعاء Gemini API ({str(e)[:90]}). تم تفعيل المحرك التحليلي الداخلي كبديل فوري."
        return get_deterministic_fallback_analysis(data, note=error_msg)
