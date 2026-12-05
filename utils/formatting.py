"""
Formatting utilities - Format tiền, ngày, parse input
"""

from typing import Tuple, Optional


def escape_markdown(text: str) -> str:
    """
    Escape các ký tự đặc biệt trong Telegram Markdown
    
    Args:
        text: Chuỗi cần escape
    
    Returns:
        Chuỗi đã escape
    """
    if not text:
        return ""
    
    # Các ký tự đặc biệt trong Markdown cần escape
    special_chars = ['_', '*', '[', ']', '(', ')', '~', '`', '>', '#', '+', '-', '=', '|', '{', '}', '.', '!']
    
    result = text
    for char in special_chars:
        result = result.replace(char, f'\\{char}')
    
    return result


def format_currency(amount: float) -> str:
    """
    Format số tiền theo định dạng Việt Nam
    
    Args:
        amount: Số tiền
    
    Returns:
        Chuỗi đã format (ví dụ: 1.500.000đ)
    """
    if amount >= 0:
        return f"{amount:,.0f}đ".replace(",", ".")
    else:
        return f"-{abs(amount):,.0f}đ".replace(",", ".")


def parse_amount(amount_str: str) -> Optional[float]:
    """
    Parse chuỗi số tiền thành số
    
    Hỗ trợ các định dạng:
    - 50000
    - 50.000
    - 50,000
    - 50k (= 50,000)
    - 1.5m (= 1,500,000)
    - 1tr (= 1,000,000)
    
    Args:
        amount_str: Chuỗi số tiền
    
    Returns:
        Số tiền đã parse, hoặc None nếu không hợp lệ
    """
    if not amount_str:
        return None
    
    # Loại bỏ khoảng trắng và ký tự đ
    amount_str = amount_str.strip().lower().replace('đ', '').replace('d', '')
    
    # Xử lý suffix đặc biệt
    multiplier = 1
    
    if amount_str.endswith('tr'):
        multiplier = 1_000_000
        amount_str = amount_str[:-2]
    elif amount_str.endswith('m'):
        multiplier = 1_000_000
        amount_str = amount_str[:-1]
    elif amount_str.endswith('k'):
        multiplier = 1_000
        amount_str = amount_str[:-1]
    
    # Loại bỏ dấu phân cách (. và ,)
    amount_str = amount_str.replace(".", "").replace(",", "")
    
    try:
        amount = float(amount_str) * multiplier
        if amount <= 0:
            return None
        return amount
    except ValueError:
        return None


def parse_transaction_input(text: str) -> Tuple[Optional[float], str]:
    """
    Parse input giao dịch từ người dùng
    
    Ví dụ:
    - "50000 Ăn sáng" -> (50000, "Ăn sáng")
    - "50k coffee" -> (50000, "coffee")
    - "1.5m Lương" -> (1500000, "Lương")
    
    Args:
        text: Chuỗi input từ người dùng
    
    Returns:
        Tuple (amount, description)
    """
    if not text:
        return None, ""
    
    parts = text.strip().split(maxsplit=1)
    
    if not parts:
        return None, ""
    
    amount = parse_amount(parts[0])
    description = parts[1] if len(parts) > 1 else ""
    
    return amount, description


def get_month_name(month: int) -> str:
    """Lấy tên tháng bằng tiếng Việt"""
    months = {
        1: "Tháng 1", 2: "Tháng 2", 3: "Tháng 3",
        4: "Tháng 4", 5: "Tháng 5", 6: "Tháng 6",
        7: "Tháng 7", 8: "Tháng 8", 9: "Tháng 9",
        10: "Tháng 10", 11: "Tháng 11", 12: "Tháng 12"
    }
    return months.get(month, f"Tháng {month}")


def get_category_emoji(category: str) -> str:
    """Get emoji for expense category"""
    emojis = {
        'living': '🏠',
        'personal': '👤',
        'work': '💼',
        'entertainment': '🎮',
        'health': '🏥',
        'food': '🍜',
        'transport': '🚗',
        'shared': '🏘',
        'other': '📝',
    }
    return emojis.get(category.lower(), '📝')


def format_expense_breakdown(summary: dict, markdown: bool = True) -> str:
    """Format chi tiêu tách bạch Cá nhân / Sống chung (tôi chi) / Tổng tôi chi."""
    personal_total = summary.get('personal_total', summary.get('total', 0))
    personal_count = summary.get('personal_count', summary.get('count', 0))
    shared_total = summary.get('shared_total', 0)
    shared_count = summary.get('shared_count', 0)
    total = summary.get('total', personal_total + shared_total)
    count = summary.get('count', personal_count + shared_count)

    bold = "*" if markdown else ""
    return (
        f"👤 Cá nhân: {format_currency(personal_total)} ({personal_count} lần)\n"
        f"🏘 Sống chung (tôi chi): {format_currency(shared_total)} ({shared_count} lần)\n"
        f"💸 {bold}Tổng tôi chi: {format_currency(total)} ({count} lần){bold}"
    )


def format_period_stats_text(
    title: str,
    sales_summary: dict,
    expense_summary: dict,
    include_revenue: bool = True,
    include_categories: bool = False,
    markdown: bool = True,
) -> str:
    """Format báo cáo thu chi tổng hợp (hôm nay / tháng này / tháng cũ)."""
    balance = sales_summary['total_profit'] - expense_summary['total']
    balance_emoji = "📈" if balance >= 0 else "📉"
    bold = "*" if markdown else ""

    text = f"{title}\n\n"
    text += f"━━━ {bold}💰 Thu nhập{bold} ━━━\n"
    if include_revenue:
        text += f"🛒 Bán: {sales_summary['sale_count']} | Doanh thu: {format_currency(sales_summary['total_revenue'])}\n"
        text += f"📈 Lợi nhuận: {format_currency(sales_summary['total_profit'])}\n\n"
    else:
        text += f"🛒 Bán: {sales_summary['sale_count']} | 📈 Lãi: {format_currency(sales_summary['total_profit'])}\n\n"

    text += f"━━━ {bold}💸 Chi tiêu{bold} ━━━\n"
    text += format_expense_breakdown(expense_summary, markdown=markdown)

    if include_categories and expense_summary.get('by_category'):
        text += "\n\n📂 Theo loại:\n"
        for cat, cat_total in expense_summary['by_category'].items():
            emoji = get_category_emoji(cat)
            label = "Sống chung" if cat == "Shared" else cat
            text += f"   {emoji} {label}: {format_currency(cat_total)}\n"
    else:
        text += "\n"

    text += f"\n━━━━━━━━━━━━━━━━━\n"
    text += f"{balance_emoji} {bold}Còn lại: {format_currency(balance)}{bold}"
    return text


def format_month_expense_detail(title: str, summary: dict) -> str:
    """Format chi tiết chi tiêu tháng (tách bạch Cá nhân / Sống chung / Tổng + theo loại + theo ngày)."""
    text = f"{title}\n\n"
    text += format_expense_breakdown(summary, markdown=False) + "\n"

    if summary.get('by_category'):
        text += "\n📂 Theo loại:\n"
        for cat, cat_total in summary['by_category'].items():
            emoji = get_category_emoji(cat)
            label = "Sống chung" if cat == "Shared" else cat
            text += f"   {emoji} {label}: {format_currency(cat_total)}\n"

    if summary.get('by_day'):
        text += "\n📅 Theo ngày:\n"
        for day, day_total in sorted(summary['by_day'].items()):
            text += f"   • Ngày {day}: {format_currency(day_total)}\n"

    return text


def format_day_expense_detail(day: int, month: int, year: int, expenses: list) -> str:
    """Format chi tiết chi tiêu trong 1 ngày (kèm cả khoản cá nhân & sống chung)."""
    if not expenses:
        return f"📅 CHI TIÊU NGÀY {day}/{month}/{year}\n\n📭 Không có chi tiêu."

    personal_items = [e for e in expenses if not e.get('is_shared') and e.get('category') != 'Shared']
    shared_items = [e for e in expenses if e.get('is_shared') or e.get('category') == 'Shared']
    personal_total = sum(float(e.get('amount', 0) or 0) for e in personal_items)
    shared_total = sum(float(e.get('amount', 0) or 0) for e in shared_items)

    day_summary = {
        'personal_total': personal_total,
        'personal_count': len(personal_items),
        'shared_total': shared_total,
        'shared_count': len(shared_items),
        'total': personal_total + shared_total,
        'count': len(expenses),
    }

    text = f"📅 CHI TIÊU NGÀY {day}/{month}/{year}\n\n"
    text += format_expense_breakdown(day_summary, markdown=False) + "\n\n"

    for i, e in enumerate(expenses, 1):
        emoji = get_category_emoji(e.get('category', ''))
        desc = e.get('description') or 'N/A'
        is_shared = e.get('is_shared') or e.get('category') == 'Shared'
        tag = " (Sống chung)" if is_shared else ""
        text += f"{i}. {emoji} {format_currency(float(e.get('amount', 0) or 0))}{tag}\n"
        text += f"   📝 {desc}\n"

    return text


def format_today_expense_detail(date: str, expenses: list, summary: dict, markdown: bool = True) -> str:
    """Format danh sách chi tiêu hôm nay kèm breakdown Cá nhân / Sống chung / Tổng."""
    bold = "*" if markdown else ""
    if not expenses:
        return f"💸 {bold}CHI TIÊU - {date}{bold}\n\n📭 Chưa có chi tiêu nào hôm nay."

    text = f"💸 {bold}CHI TIÊU - {date}{bold}\n\n"
    for e in expenses:
        emoji = get_category_emoji(e.get('category', ''))
        amt = format_currency(float(e.get('amount', 0) or 0))
        if e.get('is_shared') or e.get('category') == 'Shared':
            text += f"{emoji} {bold}Sống chung{bold}: {amt}\n"
        else:
            text += f"{emoji} {bold}Row {e['row']}{bold}: {amt}\n"
        text += f"   📝 {e.get('description', '')}\n\n"

    text += "━━━━━━━━━━━━━━━━━\n"
    text += format_expense_breakdown(summary, markdown=markdown)
    return text
