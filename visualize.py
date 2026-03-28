"""Тестовая визуализация: анализ текстов lenta.ru за 2015 год."""
import os
import json
from collections import Counter
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from wordcloud import WordCloud

NORMALIZED_DIR = "normalized dataset"


def get_month_from_folder(folder_name):
    """Извлекает номер месяца из имени папки вида '2015-01-01'."""
    try:
        return int(folder_name.split("-")[1])
    except (IndexError, ValueError):
        return None


def collect_word_stats():
    """Собирает статистику слов по месяцам."""
    monthly_words = {}  # month -> Counter
    monthly_article_count = {}

    for folder in sorted(os.listdir(NORMALIZED_DIR)):
        folder_path = os.path.join(NORMALIZED_DIR, folder)
        if not os.path.isdir(folder_path):
            continue

        month = get_month_from_folder(folder)
        if month is None:
            continue

        if month not in monthly_words:
            monthly_words[month] = Counter()
            monthly_article_count[month] = 0

        for file in os.listdir(folder_path):
            file_path = os.path.join(folder_path, file)
            if os.path.isfile(file_path):
                with open(file_path, "r", encoding="utf-8") as f:
                    text = f.read()
                words = [w for w in text.split() if len(w) > 3]
                monthly_words[month].update(words)
                monthly_article_count[month] += 1

    return monthly_words, monthly_article_count


def create_visualizations(monthly_words, monthly_article_count):
    month_names_ru = [
        "", "Январь", "Февраль", "Март", "Апрель", "Май", "Июнь",
        "Июль", "Август", "Сентябрь", "Октябрь", "Ноябрь", "Декабрь"
    ]

    # --- 1. Количество статей и слов по месяцам (bar chart) ---
    months = sorted(monthly_words.keys())
    article_counts = [monthly_article_count[m] for m in months]
    word_counts = [sum(monthly_words[m].values()) for m in months]
    labels = [month_names_ru[m] for m in months]

    fig, ax1 = plt.subplots(figsize=(14, 6))
    x = range(len(months))
    bars = ax1.bar(x, article_counts, color="#2196F3", alpha=0.8, label="Статьи")
    ax1.set_ylabel("Количество статей", color="#2196F3", fontsize=12)
    ax1.tick_params(axis='y', labelcolor="#2196F3")
    ax1.set_xticks(x)
    ax1.set_xticklabels(labels, rotation=45, ha='right', fontsize=10)

    ax2 = ax1.twinx()
    ax2.plot(x, [wc // 1000 for wc in word_counts], color="#FF5722", marker='o',
             linewidth=2.5, markersize=8, label="Слова (тыс.)")
    ax2.set_ylabel("Количество слов (тыс.)", color="#FF5722", fontsize=12)
    ax2.tick_params(axis='y', labelcolor="#FF5722")

    fig.suptitle("Lenta.ru 2015: статьи и слова по месяцам", fontsize=16, fontweight='bold')
    fig.legend(loc="upper left", bbox_to_anchor=(0.1, 0.95))
    plt.tight_layout()
    plt.savefig("chart_monthly_stats.png", dpi=150, bbox_inches='tight')
    plt.close()
    print("Saved: chart_monthly_stats.png")

    # --- 2. Топ-20 слов за весь год (horizontal bar) ---
    all_words = Counter()
    for m in monthly_words:
        all_words.update(monthly_words[m])

    top20 = all_words.most_common(20)
    words_list = [w for w, _ in reversed(top20)]
    counts_list = [c for _, c in reversed(top20)]

    fig, ax = plt.subplots(figsize=(12, 8))
    colors = plt.cm.viridis([i / len(words_list) for i in range(len(words_list))])
    ax.barh(words_list, counts_list, color=colors)
    ax.set_xlabel("Частота", fontsize=12)
    ax.set_title("Lenta.ru 2015: Топ-20 самых частых слов", fontsize=16, fontweight='bold')
    for i, (w, c) in enumerate(zip(words_list, counts_list)):
        ax.text(c + max(counts_list) * 0.01, i, f"{c:,}", va='center', fontsize=9)
    plt.tight_layout()
    plt.savefig("chart_top20_words.png", dpi=150, bbox_inches='tight')
    plt.close()
    print("Saved: chart_top20_words.png")

    # --- 3. Облако слов (wordcloud) ---
    all_text = " ".join(
        word for month in monthly_words for word, count in monthly_words[month].most_common(200)
        for _ in range(min(count, 500))
    )
    wc = WordCloud(
        width=1200, height=600,
        background_color="white",
        max_words=150,
        colormap="Dark2",
        min_font_size=10,
        max_font_size=120,
    ).generate(all_text)

    fig, ax = plt.subplots(figsize=(16, 8))
    ax.imshow(wc, interpolation='bilinear')
    ax.axis('off')
    ax.set_title("Lenta.ru 2015: Облако слов", fontsize=18, fontweight='bold', pad=20)
    plt.tight_layout()
    plt.savefig("chart_wordcloud.png", dpi=150, bbox_inches='tight')
    plt.close()
    print("Saved: chart_wordcloud.png")

    # --- 4. Тренды ключевых слов по месяцам ---
    keywords = ["россия", "украина", "сирия", "путин", "рубль", "война"]
    fig, ax = plt.subplots(figsize=(14, 7))
    for keyword in keywords:
        trend = []
        for m in months:
            total = sum(monthly_words[m].values())
            freq = monthly_words[m].get(keyword, 0) / total * 10000 if total > 0 else 0
            trend.append(freq)
        ax.plot(labels, trend, marker='o', linewidth=2, markersize=6, label=keyword)

    ax.set_ylabel("Частота на 10 000 слов", fontsize=12)
    ax.set_title("Lenta.ru 2015: Тренды ключевых слов", fontsize=16, fontweight='bold')
    ax.legend(fontsize=11)
    ax.grid(True, alpha=0.3)
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    plt.savefig("chart_trends.png", dpi=150, bbox_inches='tight')
    plt.close()
    print("Saved: chart_trends.png")


if __name__ == "__main__":
    print("Собираю статистику по месяцам...")
    monthly_words, monthly_article_count = collect_word_stats()
    print(f"Найдено месяцев: {len(monthly_words)}, "
          f"всего статей: {sum(monthly_article_count.values())}")
    create_visualizations(monthly_words, monthly_article_count)
    print("Готово!")
