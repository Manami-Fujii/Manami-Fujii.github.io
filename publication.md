---
layout: page
title: Publication
menu: 2
---


Please go to the link researchmap for the latest updates

## Journal Articles

{% comment %}
    デバッグ情報を格納するための配列を初期化
{% endcomment %}
{% assign debug_info = "" | split: "," %}

{% for paper in site.data.published_papers %}

{% comment %}
    1. null文字列を空文字列に変換し、空白を除去
       JekyllはCSVの空セルを `null` オブジェクトとして、researchmapはCSV内に `"null"` という文字列を入れることがあるため、両方に対応します。
{% endcomment %}
{% assign author_jp = paper["著者(日本語)"] | default: "" | replace: "null", "" | strip %}
{% assign author_en = paper["著者(英語)"] | default: "" | replace: "null", "" | strip %}
{% assign title_jp = paper["タイトル(日本語)"] | default: "" | replace: "null", "" | strip %}
{% assign title_en = paper["タイトル(英語)"] | default: "" | replace: "null", "" | strip %}
{% assign journal_jp = paper["誌名(日本語)"] | default: "" | replace: "null", "" | strip %}
{% assign journal_en = paper["誌名(英語)"] | default: "" | replace: "null", "" | strip %}
{% assign pub_date = paper["出版年月"] | default: "" | replace: "null", "" | strip %}


{% comment %}
    2. 英語優先で最終値を決定
{% endcomment %}
{% assign final_author = author_en %}
{% if final_author == "" %}{% assign final_author = author_jp %}{% endif %}

{% assign final_title = title_en %}
{% if final_title == "" %}{% assign final_title = title_jp %}{% endif %}

{% assign final_journal = journal_en %}
{% if final_journal == "" %}{% assign final_journal = journal_jp %}{% endif %}

{% comment %}
    3. 必須項目が空でないかチェック (Title, Author, Date)
    誌名(Journal)は欠損しても表示は継続します。
{% endcomment %}
{% assign author_ok = false %}{% if final_author != "" %}{% assign author_ok = true %}{% endif %}
{% assign title_ok = false %}{% if final_title != "" %}{% assign title_ok = true %}{% endif %}
{% assign journal_ok = false %}{% if final_journal != "" %}{% assign journal_ok = true %}{% endif %}
{% assign date_ok = false %}{% if pub_date != "" %}{% assign date_ok = true %}{% endif %}

{% if author_ok and title_ok and date_ok and journal_ok%}
  {% assign cleaned_author = final_author | replace: "[", "" | replace: "]", "" %}
- **{{ final_title }}**  
  {{ cleaned_author }}  
  *{{ final_journal }}*, {{ pub_date }}
{% elsif author_ok and title_ok %}
  {% assign cleaned_author = final_author | replace: "[", "" | replace: "]", "" %}
- **{{ final_title }}**
  {{ cleaned_author }}
  {{ pub_date }}

{% else %}
  {# ❌ 必須データが欠損しているため、スキップし、デバッグ情報を配列に追加 #}
  {% assign current_title_for_debug = final_title | default: "(Title Missing)" | escape %}
  {% assign current_debug = "SKIPPED: " | append: current_title_for_debug | append: " | Missing: " %}

  {% unless author_ok %}
    {% assign current_debug = current_debug | append: "Author, " %}
  {% endunless %}
  {% unless title_ok %}
    {% assign current_debug = current_debug | append: "Title, " %}
  {% endunless %}
  {% unless date_ok %}
    {% assign current_debug = current_debug | append: "Date, " %}
  {% endunless %}
  
  {# 最後のカンマとスペースを削除して整形 #}
  {% assign current_debug = current_debug | replace: ", $", "" | prepend: "<li>" | append: "</li>" %}
  {% assign debug_info = debug_info | push: current_debug %}
{% endif %}
{% endfor %}

<!-- debug用 -->

<!-- {% comment %}
    デバッグ情報があれば、赤文字で表示する
{% endcomment %}
{% if debug_info.size > 0 %}
<div style="color: red; border: 1px solid red; padding: 10px; margin-top: 20px;">
    <h3>⚠️ DEBUG: 以下の論文情報が欠損のためスキップされました</h3>
    <ul>
        {{ debug_info | join: "" }}
    </ul>
    <p>デバッグが完了したら、このブロックを削除してください。</p>
</div>
{% endif %} -->


## Conference Presentations

{% comment %}
    国際発表リスト: タイトル(英語)が存在し、空文字列または"null"でないもの
{% endcomment %}
{% assign intl_presentations = "" | split: "," %}
{% for item in site.data.presentations %}
  {% assign title_en = item["タイトル(英語)"] | default: "" | replace: "null", "" | strip %}
  {% if title_en != "" %}
    {% assign intl_presentations = intl_presentations | push: item %}
  {% endif %}
{% endfor %}

{% comment %}
    国内発表リスト: タイトル(英語)が欠損しており、かつタイトル(日本語)が存在するもの
{% endcomment %}
{% assign domestic_presentations = "" | split: "," %}
{% for item in site.data.presentations %}
  {% assign title_en = item["タイトル(英語)"] | default: "" | replace: "null", "" | strip %}
  {% assign title_jp = item["タイトル(日本語)"] | default: "" | replace: "null", "" | strip %}
  {% if title_en == "" and title_jp != "" %}
    {% assign domestic_presentations = domestic_presentations | push: item %}
  {% endif %}
{% endfor %}



### International Conferences
{% if intl_presentations.size > 0 %}
{% for member in intl_presentations %}
{% comment %} 国際発表は英語タイトルを必須とし、表示は英語情報を優先 {% endcomment %}
{% assign final_title = member["タイトル(英語)"] | replace: "null", "" | strip %}
{% assign final_author = member["講演者(英語)"] | default: member["講演者(日本語)"] | replace: "null", "" | strip %}
{% assign final_conf = member["会議名(英語)"] | default: member["会議名(日本語)"] | replace: "null", "" | strip %}
{% assign cleaned_date = member["発表年月日"] | replace: "null", "" | strip %}

{% comment %} タイトル、著者、会議名が揃っている場合のみ表示 {% endcomment %}
{% if final_title != "" and final_author != "" and final_conf != "" %}
- **{{ final_title }}**  
  {{ final_author | replace: "[", "" | replace: "]", "" }}  
  *{{ final_conf }}*, {{ cleaned_date }}
{% endif %}
{% endfor %}
{% endif %}

---

### Domestic Conferences
{% if domestic_presentations.size > 0 %}
{% for member in domestic_presentations %}
{% comment %} 国内発表は日本語タイトルを必須とし、表示は日本語情報を使用 {% endcomment %}
{% assign final_title = member["タイトル(日本語)"] | replace: "null", "" | strip %}
{% assign final_author = member["講演者(日本語)"] | replace: "null", "" | strip %}
{% assign final_conf = member["会議名(日本語)"] | replace: "null", "" | strip %}
{% assign cleaned_date = member["発表年月日"] | replace: "null", "" | strip %}

{% comment %} タイトル、著者、会議名が揃っている場合のみ表示 {% endcomment %}
{% if final_title != "" and final_author != "" and final_conf != "" %}
- **{{ final_title }}**  
  {{ final_author | replace: "[", "" | replace: "]", "" }}  
  *{{ final_conf }}*, {{ cleaned_date }}
{% endif %}
{% endfor %}
{% endif %}