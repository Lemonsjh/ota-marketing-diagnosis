STYLE = """
*{box-sizing:border-box}body{margin:0;background:#f3f6f5;color:#172e36;font:16px/1.55 "Microsoft YaHei",sans-serif;font-variant-numeric:tabular-nums}
main{max-width:1180px;margin:0 auto;padding:28px 24px 80px}
header,nav,.counts{display:flex;align-items:center;gap:22px;flex-wrap:wrap}
header{justify-content:space-between;padding:24px 30px;background:#163f38;color:#ddede6;border-radius:16px;font-size:14px}
a{color:#086950;text-decoration:none}a:hover{text-decoration:underline}header a{background:white;padding:9px 16px;border-radius:8px;font-weight:bold}
nav{gap:6px;margin:20px 0}button{cursor:pointer;font:inherit;font-weight:bold;padding:8px 30px;border-radius:8px;border:0;background:#e2ebe7;color:#274b43}
button[aria-pressed=true]{background:#08765c;color:white}
h1,h2,h3{margin:0 0 12px;line-height:1.4}h1{color:white;font-size:32px;margin:3px 0 7px}h2{font-size:21px}h3{font-size:17px}
small,p{font-size:14px;font-weight:400;color:#60726e}small{margin-left:.6em}p{margin:8px 0 0}
section{background:white;border:1px solid #dce6e3;border-radius:14px;padding:22px 26px;margin-bottom:18px;scroll-margin-top:16px}
.hero,.highlights{display:grid;grid-template-columns:1fr 2fr;gap:20px;align-items:center}
.hero strong{font-size:44px;line-height:1.1;color:#09654e}.hero p{font-size:16px}
.hero>div+div{border-left:1px solid #e0e9e6;padding-left:26px}
svg{display:block;width:100%;max-height:185px}text{text-anchor:middle;font-size:13px;fill:#435b58}
.breakdown{margin:0 0 18px;font-size:16px;color:#274b43}.counts{margin-bottom:12px}.up{color:#08754f}.down{color:#b83d29}.neutral{color:#435864;font-weight:400}
.highlights{grid-template-columns:1fr 1fr;align-items:stretch}.highlights>div{padding:16px 20px;border-radius:10px;background:#f1f9f5}
.highlights>div+div{background:#fff6f1}ul{padding:0;margin:0;list-style:none}li{font-size:15px;margin:8px 0;overflow-wrap:anywhere}
.scroll{overflow-x:auto}table{width:100%;min-width:780px;border-collapse:collapse;font-size:15px}
td,th{text-align:right;padding:11px 12px;border-bottom:1px solid #e6eeea;max-width:215px;overflow-wrap:anywhere}
th:first-child{text-align:left;width:24%}thead{background:#f1f6f4}th small{margin:0;display:block;font-size:13px}
tbody tr:hover{background:#f7faf9}section>div.scroll tr:last-child{background:#fff8dc;font-weight:700}
details{border-top:1px solid #e6eeea}summary{cursor:pointer;padding:14px 0;font-weight:600}summary span{float:right;color:#536d67;font-size:14px;font-weight:400}
details[open] summary{color:#086950}details[open]{padding-bottom:16px}
@media(max-width:760px){main{padding:12px}section,header{padding:16px}.hero,.highlights{grid-template-columns:1fr}.hero>div+div{padding:0;border:0}
h1{font-size:26px}h2 small{display:block;margin:6px 0}.counts{gap:10px;font-size:14px}summary span{display:block;float:none;margin-left:18px}
th:first-child{position:sticky;left:0;background:#f5f9f7;width:145px}table{font-size:14px;min-width:685px}}
"""
