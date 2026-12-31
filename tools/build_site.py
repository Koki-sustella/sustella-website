"""Generates the multi-page SUSTELLA site into site/. Copy is taken verbatim from the previous single page."""
import sys, re, html, pathlib
ROOT = pathlib.Path(sys.argv[1])
OLD = (ROOT / 'index.html').read_text(encoding='utf-8') if len(sys.argv) < 3 else pathlib.Path(sys.argv[2]).read_text(encoding='utf-8')
BASE = 'https://www.sustella-jp.com'

GA = re.search(r'<!-- Google Analytics: production domains only -->\n<script id="analytics-ga4">.*?</script>', OLD, re.S).group(0)
JSONLD = re.search(r'<script type="application/ld\+json">.*?</script>', OLD, re.S).group(0)
NOTE_STATIC = re.search(r'<div class="note-grid" id="note-articles".*?</article></div>', OLD, re.S).group(0)

STAR = '<svg class="star" viewBox="-1 -1 2 2" aria-hidden="true"><path d="M0-1 .315-.315 1 0 .315 .315 0 1-.315 .315-1 0-.315-.315Z"/></svg>'
WSTAR = '<svg viewBox="-1 -1 2 2" aria-hidden="true"><path d="M0-1 .315-.315 1 0 .315 .315 0 1-.315 .315-1 0-.315-.315Z"/></svg>'
DESC = 'SUSTELLAは、宿泊・サービス業を専門とした伴走、自走支援型のコンサルティング会社です。レベニューマネジメント、ブランディング、人材育成・仕組みづくりを通じて、お宿様の成長を支えます。'
MAILTO = 'mailto:partner@sustella-jp.com?subject=SUSTELLA%E3%80%80%E3%81%94%E7%9B%B8%E8%AB%87'
PDF = '株式会社SUSTELLA 会社案内_202610.pdf'
SHOW_PROFILE_PDF = False  # 会社案内PDFのリンクを出すときは True にする

NAV = [('/', 'TOP', 'home'), ('/service/', 'サービス内容', 'service'), ('/works/', '支援実績', 'works'), ('/about/', 'SUSTELLAについて', 'about'), ('/#process', '支援の流れ', None),
       ('/#articles', '記事・コラム', None), ('/company/', '会社概要', 'company')]


def pic(name, alt, w, h, *, sp=None, lazy=True, cls='', pos=''):
    """<picture> with WebP + JPEG, optional separate mobile crop."""
    s = ''
    if sp:
        s += f'<source media="(max-width:760px)" srcset="/assets/photos/{sp}.webp" type="image/webp"><source media="(max-width:760px)" srcset="/assets/photos/{sp}.jpg">'
    s += f'<source srcset="/assets/photos/{name}.webp" type="image/webp">'
    load = 'loading="lazy" decoding="async"' if lazy else 'fetchpriority="high" decoding="async"'
    style = f' style="object-position:{pos}"' if pos else ''
    c = f' class="{cls}"' if cls else ''
    return f'<picture{c}>{s}<img src="/assets/photos/{name}.jpg" alt="{alt}" width="{w}" height="{h}" {load}{style}></picture>'


def header(current, overlay=False):
    links = ''.join(
        f'<a href="{href}"{" aria-current=\"page\"" if current and key == current else ""}>{label}</a>' for href, label, key in NAV)
    cur = ' aria-current="page"' if current == 'contact' else ''
    return (f'<header class="site-header{" is-overlay" if overlay else ""}">'
            f'<a class="brand" href="/" aria-label="SUSTELLA トップ"><span class="wordmark">SUSTELLA{WSTAR}</span><small>REVENUE &amp; BRAND CONSULTING</small></a>'
            f'<button class="menu-toggle" id="menu-toggle" type="button" aria-expanded="false" aria-controls="main-navigation" aria-label="メニューを開く"><span>MENU</span><span class="menu-toggle-icon" aria-hidden="true"></span></button>'
            f'<nav class="site-nav" id="main-navigation" aria-label="メインナビゲーション">{links}<a class="nav-contact" href="/contact/"{cur}>お問い合わせ</a></nav></header>')


FOOTER = f'''<footer class="site-footer"><div class="wrap"><div class="footer-grid"><div><a class="brand" href="/" aria-label="SUSTELLA トップ"><span class="wordmark">SUSTELLA{WSTAR}</span><small>REVENUE &amp; BRAND CONSULTING</small></a><p class="footer-name">株式会社SUSTELLA</p><p class="footer-address">〒530-0017　大阪府大阪市北区角田町8-1<br>大阪梅田ツインタワーズ・ノース19階</p></div>
<nav class="footer-nav" aria-label="フッターナビゲーション"><a href="/">TOP</a><a href="/#process">支援の流れ</a><a href="/service/">サービス内容</a><a href="/#articles">記事・コラム</a><a href="/works/">支援実績</a><a href="/company/">会社概要</a><a href="/faq/">よくあるご質問</a><a href="/contact/">お問い合わせ</a><a href="/about/">SUSTELLAについて</a></nav></div>
<div class="footer-bottom"><div class="footer-credit"><small>Photo by Nami Kitamura</small><small>&copy; SUSTELLA Inc.</small></div><a href="/analytics-info.html">アクセス解析について</a></div></div></footer>'''

CTA_BAND = f'''<section class="cta-band" id="contact" aria-labelledby="cta-title">{pic("cta", "", 1920, 1080)}<div class="wrap reveal"><p class="eyebrow">CONTACT</p><h2 id="cta-title">宿のこれからを<br>一緒に考えませんか。</h2><p>ご相談・ヒアリングは無料で承ります。</p><a class="btn on-dark" href="/contact/">お問い合わせ</a></div></section>'''


def page(path, title, desc, body, *, current=None, overlay=False, extra_head=''):
    url = BASE + path
    return f'''<!doctype html>
<html lang="ja">
<head>
{GA}
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:site_name" content="株式会社SUSTELLA">
<meta property="og:locale" content="ja_JP">
<meta property="og:image" content="{BASE}/assets/og-image-hero.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="大阪の高層ビルを望む窓辺に立つ女性と観葉植物">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0D1B2A">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<script>document.documentElement.classList.add('js')</script>
<link rel="preload" href="/fonts/NotoSansJP.ttf" as="font" type="font/ttf" crossorigin>
<link rel="stylesheet" href="/assets/site.css">
{extra_head}</head>
<body>
<a class="skip" href="#main">本文へスキップ</a>
{header(current, overlay)}
<main id="main">
{body}
</main>
{FOOTER}
<script src="/assets/site.js" defer></script>
</body>
</html>
'''


def page_hero(photo, en, ja, alt='', sp=None):
    return (f'<section class="page-hero">{pic(photo, alt, 2000, 857, sp=sp, lazy=False)}<div class="wrap"><p class="eyebrow">{en}</p><h1>{ja}</h1>'
            f'</div></section>')


SERVICES = [
    ('revenue', 'REVENUE MANAGEMENT', 'レベニューマネジメント', '収益のみならず、宿の価値最大化を目指す。',
     ['市場・競合分析、需要予測', '販売価格・販売チャネルの最適化', 'OTAなど販売サイトの運用代行', '予算策定・実績分析の支援'], '電卓とノートパソコン、手帳が並ぶデスク'),
    ('branding', 'BRANDING', 'ブランディング', 'その宿の魅力を選ばれる価値として届ける。',
     ['宿の強み・コンセプトの整理', 'ターゲットの明確化', 'Webサイトの見せ方・訴求力の向上', '口コミ分析・情報発信方針の策定'], 'ラウンジでお客様の話に耳を傾ける代表取締役 村越 加苗'),
    ('training', 'TRAINING &amp; SYSTEMS', '人材育成・仕組みづくり', 'ノウハウを宿の中に残す。',
     ['宿泊業をテーマとした社員研修', '業務マニュアルの作成・整備', 'レベニューマネジメント業務の仕組み化', '担当者の育成・定着支援'], 'ノートパソコンの横で手帳に書き込む手元'),
]
PATH = [('一緒に考える', '課題と強みを整理', ''), ('一緒に動く', 'お宿様とともに実践', ''), ('宿の力にする', '人と仕組みに定着', ' class="path-goal"')]
STRENGTHS = [('お宿様に合う提案', '運営の実情を踏まえて'), ('収益と魅力を両立', 'その宿らしさを大切に'), ('ノウハウが残る', '人材育成と仕組み化')]
CONCERNS = ['料金設定が担当者の経験や勘に頼っている', 'OTAの運用まで手が回らない', '稼働率は高いのに収益が伸びない', 'レベニューマネジメントの専門人材がいない', '担当者が変わるとノウハウが引き継がれない', '契約中の業務委託先に<br class="sp-br">費用・品質面で課題を感じている']
FLOW = [('ヒアリング', '課題と目指す姿を共有'), ('現状分析', '販売データ・市場を確認'), ('施策のご提案', '優先順位と施策を整理'), ('伴走支援', 'お宿様とともに実行'), ('自走へ', '人と仕組みに定着')]
VALUES = [('心から寄り添う', '同じ目線で考え、ともに動く。'), ('真摯に向き合う', '宿と人を思い、責任を持って動く。'), ('可能性を広げる', 'その宿ならではの良さと、働く人の力を伸ばす。'),
          ('自立を後押しする', '築いた仕組みと経験を、宿の力として残す。'), ('アップデートする', '常に学び、知見を広げ続ける。')]
TEAM_H2 = '宿泊業を熟知した、<br>収益とブランディングの<br>プロフェッショナル'
TEAM_INTRO = 'ホテル業界18年、レベニューマネジメント約12年の実務経験を活かし、一つひとつの宿の課題に向き合います。'
GOAL_H2 = 'その宿らしさを大切に、<br>自らの力で成長し続ける宿へ。'

path_html = '<ol class="support-path" aria-label="支援の考え方">' + ''.join(f'<li{c}><h3>{h}</h3><p>{p}</p></li>' for h, p, c in PATH) + '</ol>'
strength_html = '<ul class="strength-list">' + ''.join(f'<li><h3>{h}</h3><p>{p}</p></li>' for h, p in STRENGTHS) + '</ul>'

# ---------- Home ----------
home = f'''<section class="hero" aria-label="メインビジュアル">
<div class="hero-media">{pic("hero", "高層階の大きな窓から街を見つめるSUSTELLA代表", 2400, 1500, sp="hero-sp", lazy=False)}</div>
<div class="hero-copy"><h1>一つひとつの宿が<br>その宿らしく、<br>輝き続けるために。</h1><a class="btn on-dark" href="/contact/">まずは、お気軽にご相談ください。</a><p class="hero-note">{STAR}ご相談・ヒアリングは無料で承ります。</p></div>
</section>

<section class="intro"><div class="wrap intro-grid reveal"><p class="intro-lead">SUSTELLAは、宿泊・サービス業を専門とした<br class="pc">伴走、自走支援型のコンサルティング会社です。</p>
<ul class="pillars"><li><span class="num">01</span><span>料金や販売方法を見直し、収益の向上を支えます。</span></li><li><span class="num">02</span><span>その宿ならではの魅力をお客様に伝え、選ばれる価値をつくります。</span></li><li><span class="num">03</span><span>人材育成と仕組みづくりを通じて、宿が自走できるノウハウを残します。</span></li></ul></div></section>

<section class="goal" id="philosophy"><div class="wrap goal-grid"><div class="reveal"><p class="eyebrow">GOAL</p><h2>{GOAL_H2}</h2>{path_html}<a class="btn" href="/about/">SUSTELLAについて</a></div>
<figure class="arch reveal">{pic("goal", "公園の木々に芽吹いた明るい新緑の葉", 720, 900)}</figure></div></section>

<section class="concerns" id="concerns" aria-labelledby="concerns-title"><div class="wrap concerns-grid"><div class="reveal"><p class="eyebrow">CHALLENGES</p><h2 id="concerns-title">こんな課題は<br>ありませんか？</h2></div>
<ul class="concerns-list reveal">{"".join(f"<li>{STAR}{c}</li>" for c in CONCERNS)}</ul>
<p class="concerns-response reveal"><span>その課題に、</span><br class="sp"><span><span class="response-brand">SUSTELLA</span>が向き合います。</span></p></div></section>

<section class="services" id="services"><div class="wrap"><div class="section-head reveal"><div><p class="eyebrow">SERVICES</p><h2>主な事業内容</h2></div><a class="btn" href="/service/">サービスの詳細</a></div>
<div class="service-cards">{"".join(f'<a class="service-card reveal" href="/service/#{k}"><div class="photo">{pic("svc-" + k, alt, 1200, 900)}</div><span class="en">{en}</span><h3>{ja}</h3><p>{b}</p></a>' for k, en, ja, b, _, alt in SERVICES)}</div>
<div class="services-area reveal"><p>大阪を拠点に、全国の宿を支援しています。</p><a class="btn" href="/works/">支援実績を見る</a></div></div></section>

<section class="team" id="strengths"><div class="wrap team-grid"><figure class="team-photo reveal">{pic("team", "デスクでノートパソコンに向かう代表取締役 村越 加苗", 1400, 1050)}</figure>
<div class="reveal"><p class="eyebrow">TEAM</p><h2>{TEAM_H2}</h2><p class="team-intro">{TEAM_INTRO}</p>{strength_html}
<div class="team-rep"><p><span class="title">代表取締役</span><span class="name">村越 加苗</span></p><a class="btn on-dark" href="/about/#representative">代表プロフィール</a></div></div></div></section>

<section class="process" id="process"><div class="wrap"><div class="section-head reveal"><div><p class="eyebrow">PROCESS</p><h2>ご相談から自走へ<br>5つのステップ</h2></div>
<p class="process-intro lead"><span>まずはお話を伺い、宿の現状と課題を整理し、</span><span>取り組みの実践から担当者の育成まで伴走します。</span><span>最後に、宿の皆さまが自分たちで成長を続けられる仕組みを整えます。</span></p></div>
<ol class="flow reveal" aria-label="支援の5つの段階">{"".join(f'<li class="step{" step-goal" if i == 4 else ""}"><div class="num">0{i + 1}</div><h3>{h}</h3><p>{p}</p></li>' for i, (h, p) in enumerate(FLOW))}</ol></div></section>

<section class="note-section" id="articles" aria-labelledby="articles-title"><div class="wrap"><div class="section-head reveal"><div><p class="eyebrow">NOTE</p><h2 id="articles-title">宿のこれからを考えるヒント</h2><p class="lead">料金や販売の工夫、SUSTELLAの取り組みをnoteでお届けしています。</p></div><a class="btn ext" href="https://note.com/sustella_jp" target="_blank" rel="noopener noreferrer">noteの記事一覧へ</a></div>
{NOTE_STATIC}</div></section>

{CTA_BAND}'''

home_html = page('/', '株式会社SUSTELLA｜宿泊・サービス業の収益とブランディング支援', DESC, home, current='home', overlay=True,
                 extra_head=JSONLD + '\n<script src="/assets/note.js" defer></script>\n')

# ---------- Service ----------
svc_rows = ''.join(
    f'<article class="service-detail reveal" id="{k}"><div class="photo">{pic("svc-" + k, alt, 1200, 900)}</div><div><span class="en">{en}</span><h2>{ja}</h2><p class="service-benefit">{b}</p>'
    f'<ul class="service-scope">{"".join(f"<li>{STAR}{s}</li>" for s in scope)}</ul></div></article>' for k, en, ja, b, scope, alt in SERVICES)
COMPARE_ROWS = [
    ('こんな宿に', '自社でレベニューマネジメントを行っている宿（大手ホテルなど）', 'レベニューマネジメントをこれから始める宿（小規模ホテル・旅館など）'),
    ('お悩み', '方針はあるが、作業の手が足りない', '何から見直せばよいか分からない'),
    ('支援内容', 'OTAの更新やサイトコントローラーの操作など、日々の運用作業を代行', '現状の見直しから、料金設定、OTAの運用、改善まで、<br class="pc">伴走しながら自走を支援'),
    ('料金', '月額約10万円〜（税別）', '宿の状況をうかがい、個別にご案内'),
]
STYLE_LABELS = ['こんな宿に', 'お悩み', '支援内容', '料金']
compare_html = ('<div class="styles-grid">' + ''.join(
    f'<article class="style-col"><h3>{name}</h3><dl class="style-list">'
    + ''.join(f'<div><dt>{h}</dt><dd>{row[idx]}</dd></div>' for h, row in zip(STYLE_LABELS, COMPARE_ROWS)) + '</dl></article>'
    for name, idx in [('業務代行', 1), ('伴走・自走支援', 2)]) + '</div>')
PRICES = [('業務代行', '月額約10万円〜（税別）。部屋数、利用中のOTAの数、代行する範囲に応じてお見積もりします。'),
          ('伴走・自走支援', '宿の規模と現状をうかがったうえで、個別にご案内します。')]
FAQ = [('相談はどのように進みますか？', 'オンライン（30分ほど）で、無料でご相談いただけます。メール・お電話でも承ります。'),
       ('大阪以外の宿でも依頼できますか？', 'はい、全国の宿に対応しています。普段はオンラインで進め、必要に応じて現地にうかがいます。'),
       ('部屋数の少ない旅館でも依頼できますか？', 'はい、小規模な旅館やホテルも支援しています。レベニューマネジメントが初めての宿でも、現状の見直しから一緒に進めます。'),
       ('開業前の宿でも依頼できますか？', 'はい、開業前の予約サイトへの新規掲載や、サイトコントローラーの新規導入にも対応しています。'),
       ('どの予約サイトに対応していますか？', '国内・海外のOTAと自社予約サイトに対応しています。'),
       ('今使っているサイトコントローラーのままで依頼できますか？', 'はい、現在ご利用中のサイトコントローラーに対応しています。新規導入や入れ替えにも対応しています。'),
       ('OTAの更新作業だけを頼めますか？', 'はい、自社でレベニューマネジメントを行っている宿には、更新作業だけの代行も承っています。スポットと継続のどちらもご相談いただけます。'),
       ('短い期間だけ頼めますか？', 'はい、1か月の短期集中型「WEB販売サポート mini」をご用意しています。長期契約は不要で、ご希望により2か月も承ります。'),
       ('契約の際は、どんな手続きがありますか？', '業務委託契約と秘密保持契約（NDA）を締結します。'),
       ('予約サイトのログイン情報は、どう管理されますか？', '専用ツールで暗号化して管理しています。')]
service = f'''{page_hero("page-service", "SERVICES", "サービス内容")}
<section class="services-detail"><div class="wrap"><p class="svc-lead reveal">株式会社SUSTELLAは、大阪市北区を拠点に、全国のホテル・旅館を支援しています。宿の体制に合わせて、日々の業務の代行と、伴走しながら自走を支援するコンサルティングを行います。</p>
{svc_rows}</div></section>
<section class="support-styles" id="support-styles" aria-labelledby="styles-title"><div class="wrap"><div class="styles-inner"><div class="section-head reveal"><div><p class="eyebrow">SUPPORT STYLES</p><h2 id="styles-title">宿に合わせた2つの支援</h2></div></div>
<div class="reveal">{compare_html}<p class="compare-note">どちらが合うか分からない場合も、ご相談ください。ヒアリングは無料で承ります。</p></div></div></div></section>
<section class="plans" id="plans" aria-labelledby="plans-title"><div class="wrap"><div class="section-head reveal"><div><p class="eyebrow">SOLUTIONS</p><h2 id="plans-title">一つひとつの宿に、最適な支援を</h2></div></div>
<div class="reveal"><table class="plans-table"><thead><tr><th scope="col">プラン</th><th scope="col">内容</th><th scope="col">契約期間の目安</th></tr></thead><tbody><tr><th scope="row">レベニューマネジメント業務</th><td data-column="内容">市場分析・需要予測にもとづく価格最適化<br>販売チャネルの運用、定例報告</td><td data-column="契約期間の目安">6か月〜</td></tr><tr><th scope="row">販売サイト全般の運用代行</th><td data-column="内容">OTA・自社サイトのプラン登録、掲載内容の更新など</td><td data-column="契約期間の目安">スポット・継続</td></tr><tr><th scope="row">プロジェクト伴走</th><td data-column="内容">ブランドの再構築、レベニューマネジメント体制の構築<br>業務マニュアルの作成など</td><td data-column="契約期間の目安">3か月〜</td></tr><tr><th scope="row">社内研修</th><td data-column="内容">宿泊業をテーマにした社員研修</td><td data-column="契約期間の目安">半日〜</td></tr></tbody></table>
<div class="price-block reveal" id="price"><p class="eyebrow">PRICE</p><h2>料金</h2><dl class="price-list">{"".join(f'<div><dt>{h}</dt><dd>{t}</dd></div>' for h, t in PRICES)}</dl><p class="price-note">ご相談・ヒアリングは無料で承ります。</p></div><div class="plans-consult"><a class="btn" href="/downloads/">サービス資料を見る</a><a class="btn solid" href="/contact/">まずは、お気軽にご相談ください。</a></div>
<div class="svc-more reveal"><a class="btn" href="/faq/">よくあるご質問</a><a class="btn" href="/works/">支援実績を見る</a></div></div></div></section>
{CTA_BAND}'''
service_html = page('/service/', 'ホテル・旅館のレベニューマネジメント・OTA運用代行｜大阪・株式会社SUSTELLA',
                    '大阪市北区の株式会社SUSTELLAは、ホテル・旅館のレベニューマネジメント、OTA運用代行、ブランディング、人材育成を行う会社です。大手ホテルの業務代行から、小規模旅館の伴走・自走支援まで全国対応。相談無料。', service, current='service')

# ---------- About ----------
about = f'''{page_hero("page-about", "ABOUT US", "SUSTELLAについて")}
<section class="goal" id="philosophy"><div class="wrap goal-grid goal-solo"><div class="reveal"><p class="eyebrow">GOAL</p><h2>{GOAL_H2}</h2>{path_html}</div></div></section>
<section class="values" id="values"><div class="wrap"><div class="section-head reveal"><div><p class="eyebrow">VALUES</p><h2>私たちが大切にする行動</h2></div></div>
<ol class="values-grid">{"".join(f'<li class="reveal"><span class="values-number">0{i + 1}</span><h3>{h}</h3><p>{p}</p></li>' for i, (h, p) in enumerate(VALUES))}</ol></div></section>
<section class="team-section" id="team"><div class="wrap team-lead reveal"><div><p class="eyebrow">TEAM</p><h2>{TEAM_H2}</h2></div><p>{TEAM_INTRO}</p>{strength_html}</div></section>
<section class="representative" id="representative"><div class="wrap representative-profile"><div class="reveal"><p class="eyebrow">REPRESENTATIVE</p><p class="representative-title">代表取締役</p><p class="representative-name">村越 加苗</p><p class="representative-intro">フロント業務から複数ホテルの収益戦略まで、幅広い実務経験を持つレベニューマネジメントのプロフェッショナル。</p>
<ul>{"".join(f"<li>{STAR}<span>{t}</span></li>" for t in ["オリエンタルランドグループホテル勤務", "JR西日本グループホテル勤務", "ホテル業界経験18年", "レベニューマネジメント経験12年", "シティホテル・宿泊特化型ホテル双方の経験", "複数施設の販売戦略統括経験"])}</ul></div>
<picture class="representative-photo reveal"><source srcset="/assets/photos/representative.webp" type="image/webp"><img src="/assets/photos/representative.jpg" alt="株式会社SUSTELLA 代表取締役 村越 加苗" width="720" height="900" loading="lazy" decoding="async"></picture></div></section>
{CTA_BAND}'''
about_html = page('/about/', 'SUSTELLAについて｜株式会社SUSTELLA',
                  'その宿らしさを大切に、自らの力で成長し続ける宿へ。SUSTELLAが目指す姿、大切にする行動、代表取締役 村越 加苗のプロフィールをご紹介します。', about, current='about')

# ---------- Company ----------
PROFILE_LINK = (f'<a class="profile-download reveal" aria-label="会社案内PDFをダウンロード" href="/{PDF}" download="{PDF}"><span><strong>COMPANY PROFILE</strong><small>会社案内 ／ PDF ／ 1.9 MB</small></span><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M10 3v10m-4-4 4 4 4-4M4 16h12"/></svg></a>') if SHOW_PROFILE_PDF else ''
company = f'''{page_hero("page-company", "COMPANY PROFILE", "会社概要", sp="page-company-sp")}
<section class="company-profile" id="company"><div class="wrap company-solo">
<dl class="company-facts reveal"><div><dt>社名</dt><dd>株式会社SUSTELLA</dd></div><div><dt>設立</dt><dd>2026年10月1日</dd></div><div><dt>所在地</dt><dd>〒530-0017<br>大阪府大阪市北区角田町8-1<br>大阪梅田ツインタワーズ・ノース19階</dd></div><div><dt>代表者</dt><dd>代表取締役　村越 加苗</dd></div><div><dt>適格請求書発行事業者<br>登録番号</dt><dd>T9120001289488</dd></div><div><dt>事業内容</dt><dd>宿泊業・サービス業を対象としたレベニューマネジメントおよびブランディングのコンサルティング、OTA運用代行、人材育成</dd></div><div><dt>対応エリア</dt><dd>大阪を拠点に全国</dd></div><div><dt>お問い合わせ</dt><dd><a href="mailto:partner@sustella-jp.com">partner@sustella-jp.com</a><br><a href="tel:0676688645">06-7668-8645</a></dd></div></dl>
{PROFILE_LINK}</div></section>
{CTA_BAND}'''
company_html = page('/company/', '会社概要｜株式会社SUSTELLA', '株式会社SUSTELLAの会社概要。大阪梅田を拠点に、宿泊業・サービス業を対象としたレベニューマネジメントおよびブランディングのコンサルティングを行っています。', company, current='company')

# ---------- Contact ----------
contact = f'''{page_hero("page-contact", "CONTACT", "お問い合わせ")}
<section class="contact" id="contact"><div class="wrap contact-grid"><div class="reveal"><p class="eyebrow">CONTACT</p><h2>宿のこれからを<br>一緒に考えませんか。</h2></div>
<div class="reveal"><p class="consult-free">ご相談・ヒアリングは無料で承ります。</p><p>お宿様の現状や課題をお伺いし、SUSTELLAがお手伝いできることをご案内します。<br class="pc">ご相談のみでもお気軽にお問い合わせください。</p>
<div class="contact-panel" style="margin-top:40px"><p class="label">E-MAIL</p><a class="email" href="mailto:partner@sustella-jp.com">partner@sustella-jp.com</a><a class="btn solid ext" href="{MAILTO}">メールで相談する</a>
<small>メールアプリが開きます。施設名・お名前・ご相談内容をお知らせください。<br>料金は、宿の規模やご支援の範囲に応じて個別にお見積もりいたします。</small><hr><p class="label">TEL</p><a class="tel" href="tel:0676688645">06-7668-8645</a></div></div></div></section>'''
contact_html = page('/contact/', 'お問い合わせ｜株式会社SUSTELLA', 'ご相談・ヒアリングは無料で承ります。お宿様の現状や課題をお伺いし、SUSTELLAがお手伝いできることをご案内します。', contact, current='contact')

# ---------- FAQ ----------
faq = f'''{page_hero("page-service", "FAQ", "よくあるご質問")}
<section class="faq-page"><div class="wrap works-wrap"><div class="faq-list reveal">{"".join(f'<div class="faq-item"><h3>{q}</h3><p>{a}</p></div>' for q, a in FAQ)}</div>
<div class="plans-consult works-links reveal"><a class="btn" href="/service/">サービス内容を見る</a><a class="btn" href="/works/">支援実績を見る</a></div></div></section>
{CTA_BAND}'''
faq_html = page('/faq/', 'よくあるご質問｜株式会社SUSTELLA', '株式会社SUSTELLAへのよくあるご質問。ご相談の進め方、対応エリア、開業前のご依頼、対応している予約サイトやサイトコントローラー、短期のご依頼、契約の手続き、ログイン情報の管理についてお答えします。', faq, current='service')

# ---------- Works ----------
# 実績を足すときは、WORKS に同じ形の dict を1件追加する。
WORKS = [
    {'id': 'izutsuya', 'name': '料理旅館 井筒屋様', 'photo': 'work-izutsuya', 'photo_alt': '夜の明かりがともる料理旅館 井筒屋の外観と玄関',
     'facts': [('所在地', '京都府与謝野町'), ('業態', '料理旅館'), ('支援開始', '2026年11月'), ('支援内容', '伴走・自走支援（現状の見直し、料金設定、OTAの運用、公式サイトの修正）')],
     'background': '宿の仕事に追われ、新しい予約サイトの登録まで手が回らない状況でした。宿泊料金の決め方にも悩まれていました。',
     'approach': '支援を始める前に現地を訪ね、実際に宿泊して、宿の様子や女将の考えをうかがいました。',
     'actions': [('OTA', '予約サイトの登録と、プラン・掲載内容の更新を代行'), ('料金', '宿泊料金を見直し、設定まで担当'), ('公式サイト', '掲載内容を見直し、修正を代行'), ('報告', '実施した内容を、毎月同じ形式のレポートで共有')],
     'voice': 'これまでやることが多すぎて、他のサイトの登録まで手が回らなかったので、本当に助かっています！これまでできなかったSNSの広告手法を色々試す時間ができて、毎日とても楽しいです。しかも毎回とても迅速に対応してくださり、ありがとうございます！',
     'voice_by': '料理旅館 井筒屋　女将　鈴木様'},
]
works_html_items = ''.join(
    f'<article class="work reveal" id="{w["id"]}"><h2>{w["name"]}</h2>'
    + (f'<figure class="work-photo">{pic(w["photo"], w["photo_alt"], 1600, 1067)}</figure>' if w.get('photo') else '') +
    f'<dl class="company-facts work-facts">{"".join(f"<div><dt>{h}</dt><dd>{t}</dd></div>" for h, t in w["facts"])}</dl>'
    f'<h3>ご相談の背景</h3><p>{w["background"]}</p>'
    f'<h3>取り組んだこと</h3><p>{w["approach"]}</p><ul class="service-scope work-scope">{"".join(f"<li>{STAR}<span><strong>{h}</strong>：{t}</span></li>" for h, t in w["actions"])}</ul>'
    f'<h3>お客様の声</h3><blockquote class="work-voice"><p>{w["voice"]}</p><cite>{w["voice_by"]}</cite></blockquote></article>'
    for w in WORKS)
# 準備中の枠。宿の業態・地域が決まっている枠は名前を、未定の枠は None を入れる。
# 実績を1件足したら、対応する枠を消す（空にすると非表示）。
PENDING_WORKS = ['ホテル（宮崎県宮崎市）', None]
pending_html = ('<div class="works-pending reveal">' + ''.join(
    f'<div class="work-pending"><p class="eyebrow">COMING SOON</p><p class="work-pending-title">{name or "事例を準備中です"}</p>'
    f'<p>{"事例を準備中です。" if name else ""}掲載の準備が整いしだい、順次ご紹介します。</p></div>' for name in PENDING_WORKS) + '</div>') if PENDING_WORKS else ''
works = f'''{page_hero("page-works", "WORKS", "支援実績")}
<section class="works"><div class="wrap works-wrap"><p class="works-lead reveal">SUSTELLAがお手伝いしている宿と、その取り組みをご紹介します。</p>
{works_html_items}
{pending_html}
<div class="plans-consult works-links reveal"><a class="btn" href="/service/">サービス内容を見る</a></div></div></section>
{CTA_BAND}'''
works_html = page('/works/', '支援実績｜株式会社SUSTELLA', '株式会社SUSTELLAの支援実績。京都府与謝野町の料理旅館 井筒屋様での、現状の見直しから料金設定、OTA運用まで、伴走しながら自走を支援する取り組みをご紹介します。', works, current='works')

# ---------- Downloads ----------
MATERIALS = [
    ('web-sales-support-mini', 'WEB販売サポート <span>mini</span>', 'WEB販売サポート mini', '1ヶ月の短期集中型WEB販売支援。宿泊プランや写真、販売サイトの掲載情報を整え、更新作業まで行います。', 'PDF ／ A4・1ページ ／ 約1.5 MB'),
    ('web-sales-support', 'WEB販売サポート', 'WEB販売サポート', '宿泊業界の専門知識と運用ノウハウを活かし、施策提案から日々の販売実務まで一貫して支援します。', 'PDF ／ A3見開き・2ページ ／ 約1.7 MB'),
]
mat_html = ''.join(
    f'<article class="material reveal"><a class="material-preview" href="/downloads/{k}.pdf" target="_blank" rel="noopener" aria-label="{plain}のPDFを閲覧（別のタブ）"><img src="/downloads/{k}-cover.jpg" alt="{plain}のご案内表紙" width="800" height="1132" loading="lazy" decoding="async"></a>'
    f'<div class="material-info"><h2>{title}</h2><p class="material-summary">{summary}</p><p class="material-meta">{meta}</p>'
    f'<div class="material-buttons"><a class="btn solid ext" href="/downloads/{k}.pdf" target="_blank" rel="noopener">資料を見る</a><a class="btn dl" href="/downloads/{k}.pdf" download>ダウンロード</a></div></div></article>'
    for k, title, plain, summary, meta in MATERIALS)
downloads = f'''{page_hero("page-downloads", "DOWNLOADS", "サービス資料のご案内")}
<section class="downloads"><div class="wrap"><p class="downloads-lead reveal">WEB販売サポートのご案内を閲覧・ダウンロードいただけます。</p>
<div class="materials">{mat_html}</div>
<div class="downloads-contact reveal"><p>サービスに関するご質問・ご相談もお気軽にお問い合わせください。</p><a class="btn" href="/contact/">お問い合わせ</a></div></div></section>'''
downloads_html = page('/downloads/', 'サービス資料のご案内｜株式会社SUSTELLA', '宿泊施設向けWEB販売サポート mini・WEB販売サポートのご案内を閲覧・ダウンロードできます。', downloads, current='service')

out = {'index.html': home_html, 'service/index.html': service_html, 'about/index.html': about_html, 'company/index.html': company_html, 'contact/index.html': contact_html, 'downloads/index.html': downloads_html, 'works/index.html': works_html, 'faq/index.html': faq_html}
for rel, text in out.items():
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding='utf-8')
    print(rel, len(text))
