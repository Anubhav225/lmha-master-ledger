"""
Enterprise LMMHA Master Ledger & Sanction Manager v4.0
ALL 492 Major Heads from LMMHACS1097 dated 31-03-2026
Dual Input: Dropdown + Text | Strict Hierarchy Validator | Smart Allocator
"""
import streamlit as st
import pandas as pd
import io, json, re, datetime

st.set_page_config(
    page_title="LMMHA Ledger & Sanction Manager",
    page_icon="🏛️", layout="wide", initial_sidebar_state="expanded"
)

st.markdown("""
<style>
html,body,[class*="css"]{font-family:'Georgia',serif;font-size:17px!important}
section[data-testid="stSidebar"]{background:#0d2137}
section[data-testid="stSidebar"] *{color:#e8f4fd!important}
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3{color:#f0c040!important}
.main-title{background:linear-gradient(135deg,#0d2137 0%,#1a4a6e 100%);
  color:#fff;padding:22px 30px;border-radius:10px;
  border-left:8px solid #f0c040;margin-bottom:18px}
.main-title h1{color:#fff;font-size:2rem;margin:0 0 6px 0}
.main-title p{color:#c8dff0;font-size:1rem;margin:0}
button[data-baseweb="tab"]{font-size:1.05rem!important;font-weight:700!important;padding:10px 18px!important}
button[data-baseweb="tab"][aria-selected="true"]{
  background:#0d2137!important;color:#f0c040!important;border-bottom:3px solid #f0c040!important}
.result-block{background:#0d2137;color:#f0f8ff;border-radius:8px;
  padding:22px 26px;font-family:'Courier New',monospace;font-size:1rem;
  line-height:1.8;border:2px solid #f0c040;white-space:pre-wrap;word-break:break-word}
.ok-box{background:#d4edda;border-left:6px solid #28a745;padding:14px 18px;
  border-radius:6px;margin:8px 0;font-size:1rem;color:#155724}
.warn-box{background:#fff3cd;border-left:6px solid #ffc107;padding:14px 18px;
  border-radius:6px;margin:8px 0;font-size:1rem;color:#856404}
.err-box{background:#f8d7da;border-left:6px solid #dc3545;padding:14px 18px;
  border-radius:6px;margin:8px 0;font-size:1rem;color:#721c24}
.info-box{background:#d1ecf1;border-left:6px solid #17a2b8;padding:14px 18px;
  border-radius:6px;margin:8px 0;font-size:1rem;color:#0c5460}
label{font-size:1rem!important;font-weight:600!important}
.stButton>button{font-size:1.05rem!important;font-weight:700!important;
  padding:10px 28px!important;border-radius:6px!important}
div[data-testid="metric-container"]{background:#eef6ff;border:1px solid #b8d4ed;
  border-radius:8px;padding:14px}
</style>
""", unsafe_allow_html=True)
MASTER_MAP = {
    "0005":{"name":"Central Goods and Services Tax (CGST)","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Sale proceeds of confiscated Goods","minors":{"800":"Other Receipts or Expenditure"}},
        "02":{"name":"Fees, Fines and Penalties.","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "0006":{"name":"State Goods and Services Tax (SGST)","sub_majors":{
        "00":{"name":"General","minors":{"101":"Tax (2),","102":"Interest","103":"Penalty","104":"Fees","105":"Input Tax Credit cross utilisation of SGST and","106":"Apportionment of IGST-Transfer-in of Tax","107":"Apportionment of IGST-Transfer-in of Interest","108":"Apportionment of IGST-Transfer-in of Penalty","109":"Sale proceeds of confiscated Goods","110":"Advance apportionment from IGST","500":"Receipts awaiting transfer to other Minor","800":"Other Receipts"}},
        "01":{"name":"Sale proceeds of confiscated Goods","minors":{"800":"Other Receipts or Expenditure"}},
        "02":{"name":"Fees, Fines and Penalties.","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "0007":{"name":"Union Territory Goods and Services Tax (UTGST)","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Sale proceeds of confiscated Goods","minors":{"500":"Receipts awaiting transfer to other Minor","800":"Other Receipts"}},
        "02":{"name":"Fees, Fines and Penalties.","minors":{"101":"Tax (2),","102":"Interest","103":"Penalty","104":"Fees","105":"Input Tax Credit cross utilisation of UTGST","106":"Apportionment of IGST-Transfer-in of Tax","107":"Apportionment of IGST-Transfer-in of Interest","108":"Apportionment of IGST-Transfer-in of Penalty","109":"Sale proceeds of confiscated Goods","110":"Advance apportionment from IGST","500":"Receipts awaiting transfer to other Minor","800":"Other Receipts"}},
        "03":{"name":"Dadra and Nagar Haveli","minors":{"101":"Tax (2),","102":"Interest","103":"Penalty","104":"Fees","105":"Input Tax Credit cross utilisation of UTGST","106":"Apportionment of IGST-Transfer-in of Tax","107":"Apportionment of IGST-Transfer-in of Interest","108":"Apportionment of IGST-Transfer-in of Penalty","109":"Sale proceeds of confiscated Goods","110":"Advance apportionment from IGST","500":"Receipts awaiting transfer to other Minor","800":"Other Receipts"}},
        "04":{"name":"Lakshadweep","minors":{"101":"Tax (2),","102":"Interest","103":"Penalty","104":"Fees","105":"Input Tax Credit cross utilisation of UTGST","106":"Apportionment of IGST-Transfer-in of Tax","107":"Apportionment of IGST-Transfer-in of Interest","108":"Apportionment of IGST-Transfer-in of Penalty","109":"Sale proceeds of confiscated Goods","110":"Advance apportionment from IGST","500":"Receipts awaiting transfer to other Minor","800":"Other Receipts"}},
        "05":{"name":"Andaman and Nicobar","minors":{"101":"Tax (2),","102":"Interest","103":"Penalty","104":"Fees","105":"Input Tax Credit cross utilisation of UTGST","106":"Apportionment of IGST-Transfer-in of Tax","107":"Apportionment of IGST-Transfer-in of Interest","108":"Apportionment of IGST-Transfer-in of Penalty","109":"Sale proceeds of confiscated Goods","110":"Advance apportionment from IGST","500":"Receipts awaiting transfer to other Minor","800":"Other Receipts"}},
        "06":{"name":"Other Territory","minors":{"101":"Tax (2),","102":"Interest","103":"Penalty","104":"Fees","105":"Input Tax Credit cross utilisation of UTGST","106":"Apportionment of IGST-Transfer-in of Tax","107":"Apportionment of IGST-Transfer-in of Interest","108":"Apportionment of IGST-Transfer-in of Penalty","109":"Sale proceeds of confiscated Goods","110":"Advance apportionment from IGST","500":"Receipts awaiting transfer to other Minor","800":"Other Receipts"}},
        "07":{"name":"Ladakh","minors":{"101":"Tax (2),","102":"Interest","103":"Penalty","104":"Fees","105":"Input Tax Credit cross utilisation of UTGST","106":"Apportionment of IGST-Transfer-in of Tax","107":"Apportionment of IGST-Transfer-in of Interest","108":"Apportionment of IGST-Transfer-in of Penalty","109":"Sale proceeds of confiscated Goods","110":"Advance apportionment from IGST","500":"Receipts awaiting transfer to other Minor","800":"Other Receipts"}}
    }},
    "0008":{"name":"Integrated Goods and Services Tax","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Sale proceeds of confiscated Goods","minors":{"101":"Cess (1),","102":"Interest","103":"Penalty","104":"Fees","105":"Input Tax Credit cross utilisation between IGST & CGST","106":"Input Tax Credit cross utilisation between IGST & SGST","107":"Input Tax Credit cross utilisation between IGST & UTGST","109":"Sale proceeds of confiscated Goods","500":"Receipts awaiting transfer to other Minor Heads","800":"Other Receipts","901":"Share of net proceeds assigned to States (9)","950":"Apportionment of IGST-Transfer out of Tax Component to","951":"Apportionment of IGST-Transfer out of Interest Component","952":"Apportionment of IGST-Transfer out of Penalty Component","953":"Apportionment of IGST-Transfer out of Tax Component to","954":"Apportionment of IGST-Transfer out of Interest Component","955":"Apportionment of IGST-Transfer out of Penalty Component","956":"Apportionment of IGST-Transfer out of Tax Component to","957":"Apportionment of IGST-Transfer out of Interest Component","958":"Apportionment of IGST-Transfer out of Penalty Component","959":"Advance apportionment of IGST to CGST","960":"Advance apportionment of IGST to SGST (10),","961":"Advance apportionment of IGST to UTGST (10),"}},
        "02":{"name":"Fees, Fines and Penalties.","minors":{"101":"Cess (1),","102":"Interest","103":"Penalty","104":"Fees","105":"Input Tax Credit cross utilisation between IGST & CGST","106":"Input Tax Credit cross utilisation between IGST & SGST","107":"Input Tax Credit cross utilisation between IGST & UTGST","109":"Sale proceeds of confiscated Goods","500":"Receipts awaiting transfer to other Minor Heads","901":"Share of net proceeds assigned to States","745":"Transfer of Tax component of un-apportioned IGST to the","746":"Transfer of Interest component of un-apportioned IGST to","747":"Transfer of Penalty component of un-apportioned IGST to","748":"Transfer of Fees component of un-apportioned IGST to the","749":"Transfer of Others component of un-apportioned IGST to the","800":"Other Receipts","945":"Amount of Tax component met from the Deposits for Un-","946":"Amount of Interest component met from the Deposits for","947":"Amount of Penalty component met from the Deposits for Un-","948":"Amount of Fees component met from the Deposits for Un-","949":"Amount of Others component met from the Deposits for Un-","950":"Apportionment of IGST-Transfer out of Tax Component to","951":"Apportionment of IGST-Transfer out of Interest Component","952":"Apportionment of IGST-Transfer out of Penalty Component","953":"Apportionment of IGST-Transfer out of Tax Component to","954":"Apportionment of IGST-Transfer out of Interest Component","955":"Apportionment of IGST-Transfer out of Penalty Component","956":"Apportionment of IGST-Transfer out of Tax Component to","957":"Apportionment of IGST-Transfer out of Interest Component","958":"Apportionment of IGST-Transfer out of Penalty Component","959":"Advance apportionment of IGST to CGST","960":"Advance apportionment of IGST to SGST (10),","961":"Advance apportionment of IGST to UTGST (10),","962":"Apportionment of IGST-Transfer out of Fees Component to","963":"Apportionment of IGST-Transfer out of Others Component","964":"Apportionment of IGST-Transfer out of Fees Component to","965":"Apportionment of IGST-Transfer out of Others Component","966":"Apportionment of IGST-Transfer out of Fees Component to","967":"Apportionment of IGST-Transfer out of Others Component to"}}
    }},
    "0009":{"name":"Goods and Services Tax Compensation Cess","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "0020":{"name":"Corporation Tax","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "0021":{"name":"Non-Corporate Tax","sub_majors":{
        "00":{"name":"General","minors":{"504":"Primary Education Cess"}}
    }},
    "0022":{"name":"Taxes on Agricultural Income","sub_majors":{
        "00":{"name":"General","minors":{"101":"Tax Collections","103":"Surcharge","800":"Other Receipts"}}
    }},
    "0023":{"name":"Hotel Receipts Tax","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "0024":{"name":"Interest Tax","sub_majors":{
        "00":{"name":"General","minors":{"102":"Collection under the Interest Tax Act","103":"Penalties","500":"Receipts Awaiting Transfer To Other Minor","800":"Other Receipts","901":"Share of net proceeds assigned to States"}}
    }},
    "0026":{"name":"Fringe Benefit Tax","sub_majors":{
        "00":{"name":"General","minors":{"101":"Collection under Fringe Benefit Tax","102":"Penalty","103":"Interest","104":"Surcharge","500":"Receipts Awaiting Transfer To Other Minor","504":"Primary Education Cess","505":"Secondary and Higher Education Cess","800":"Other Receipts","901":"Share of net proceeds assigned to States"}}
    }},
    "0028":{"name":"Other Taxes on Income and Expenditure","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "0029":{"name":"Land Revenue","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "0030":{"name":"Stamps and Registration Fees","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Stamps-Judicial 101 Court Fees realised in stamps","minors":{"102":"Sale of Stamps","800":"Other Receipts"}},
        "02":{"name":"Stamps-Non-Judicial 102 Sale of Stamps","minors":{"103":"Duty on Impressing of Documents","800":"Other Receipts","901":"Deduct-Payments to Local bodies of net"}},
        "03":{"name":"Registration Fees 104 Fees for registering documents","minors":{"800":"Other Receipts"}}
    }},
    "0031":{"name":"Miscellaneous Tax Receipts","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Estate Duty","minors":{"101":"Ordinary Collections","102":"Penalties","901":"Share of net proceeds assigned to States"}},
        "02":{"name":"Gift Tax 101 Ordinary Collections","minors":{"102":"Penalties","103":"Interest","104":"Surcharge","901":"Share of net proceeds assigned to States"}}
    }},
    "0032":{"name":"Taxes on Wealth","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "0034":{"name":"Securities Transaction Tax","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "0035":{"name":"Taxes on Immovable Property other than Agricultural Land","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts"}}
    }},
    "0036":{"name":"Commodities Transaction Tax","sub_majors":{
        "00":{"name":"General","minors":{"101":"Collection under Commodities Transaction","102":"Penalty","103":"Interest","901":"Share of net proceeds assigned to States"}}
    }},
    "0037":{"name":"Customs","sub_majors":{
        "00":{"name":"General","minors":{"102":"Exports","103":"Cesses on Exports","104":"Sale of Gold by Public auction","105":"Sale proceeds of confiscated goods","106":"Receipts of advance payments from assesses","107":"Anti Dumping Duty","108":"Safeguard Duty","109":"Additional Duty of Customs on Tea and Tea","504":"Primary Education Cess","505":"Secondary and Higher Education Cess","507":"Road and Infrastructure Cess","508":"Social Welfare Surcharge","509":"Health Cess","510":"Agriculture Infrastructure and Development","511":"Additional Customs Duties on Motor Spirit","512":"Additional Customs Duties on High Speed","800":"Other Receipts","901":"Share of net proceeds assigned to States"}}
    }},
    "0038":{"name":"Union Excise Duties","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Shareable Duties 101 Basic Excise Duties","minors":{"102":"Auxiliary Duties of Excise","103":"Additional Excise Duties on mineral products","104":"Special Excise Duties","901":"Share of net proceeds assigned to States"}},
        "02":{"name":"Duties assigned to States 101 Additional Excise Duties in lieu of Sales Tax","minors":{"102":"Excise duty on generation of power","901":"Share of net proceeds assigned to States"}},
        "03":{"name":"Non-Sharable Duties 101 Regulatory Excise Duties","minors":{"102":"Auxiliary Duties of Excise","103":"Special Excise Duties","104":"Additional Excise Duties on Textiles and","105":"Additional Excise Duties on TV Sets","106":"Additional Excise Duties on indigenous motor","107":"Additional Excise Duty on High Speed Diesel","108":"National Calamity Contingent Duty","109":"Special Additional Excise Duties","110":"Additional Duty of Excise on Tea and Tea","111":"Additional duty of Excise on Pan Masala and","112":"Clean Energy Cess","504":"Primary Education Cess","505":"Secondary and Higher Education Cess","506":"Infrastructure Cess","507":"Road and Infrastructure Cess","508":"Agriculture Infrastructure and Development","800":"Other Duties"}},
        "04":{"name":"Cesses on Commodities A Minor head for each Commodity","minors":{"800":"Other Receipts or Expenditure"}},
        "60":{"name":"Other Receipts’ 101 Sale proceeds of confiscated goods","minors":{"500":"Receipts awaiting transfers to other minor","800":"Other Receipts"}}
    }},
    "0039":{"name":"State Excise","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "0040":{"name":"Taxes on Sales Trade etc.","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "0041":{"name":"Taxes on Vehicles","sub_majors":{
        "00":{"name":"General","minors":{"102":"Receipts under the State Motor Vehicles","800":"Other Receipts"}}
    }},
    "0042":{"name":"Taxes on Goods and Passengers","sub_majors":{
        "00":{"name":"General","minors":{"102":"Tolls on Roads","103":"Tax Collections - Passenger Tax","104":"Tax Collection - Goods Tax.","106":"Tax on entry of goods into Local Areas","800":"Other Receipts"}}
    }},
    "0043":{"name":"Taxes and Duties on Electricity","sub_majors":{
        "00":{"name":"General","minors":{"101":"Taxes on consumption and sale of Electricity","102":"Fees under the Indian Electricity Rules","103":"Fees for the electrical inspection of cinemas","800":"Other Receipts"}}
    }},
    "0044":{"name":"Service Tax","sub_majors":{
        "00":{"name":"General","minors":{"224":"All Taxable Services(3)*","225":"Other Taxable Services","504":"Primary Education Cess","505":"Secondary and Higher Education Cess","506":"Swachh Bharat Cess","507":"Krishi Kalyan Cess","901":"Share of net proceeds assigned to States"}}
    }},
    "0045":{"name":"Other Taxes and Duties on Commodities and Services","sub_majors":{
        "00":{"name":"General","minors":{"102":"Betting Tax","103":"Tax on Railway passenger fares","104":"Foreign Travel Tax","105":"Luxury Tax","106":"Tax on Postal Articles","107":"Inland Air travel tax","108":"Receipts under Education Cess Act.","109":"Receipts under Health Cess Act","110":"Receipts under the Water (Prevention and","111":"Taxes on Advertisement exhibited in Cinema","112":"Receipts from Cesses Under Other Acts (1)","113":"Receipts under Raw Jute Taxation Acts","114":"Receipts under the Sugarcane (Regulations,","115":"Forest Development Tax","116":"Foreign Exchange Conservation (Travel) Tax.","117":"Receipts under Research and Development","118":"Cable Tax","119":"Equalisation Levy","120":"Health Security se National Security Cess","800":"Other Receipts","901":"Share of net proceeds assigned to States"}}
    }},
    "0046":{"name":"Currency Coinage and Mint","sub_majors":{
        "00":{"name":"General","minors":{"102":"Bank Note Press","103":"Security Paper Mill","105":"Mint Receipts","106":"Receipts of Silver refinery","226":"Profits from Circulation of small coins","800":"Other Receipts"}}
    }},
    "0047":{"name":"Other Fiscal Services","sub_majors":{
        "00":{"name":"General","minors":{"102":"Share of Profits on Sale of Gold by I.M.F.","105":"India Security Press, Nasik","107":"Security Printing Press Hyderabad","109":"Prevention of Money Laundering Act, 2002","110":"Remuneration amount credited to Special","111":"Fines, Penalties & Forfeitures","800":"Other Receipts"}}
    }},
    "0049":{"name":"Interest Receipts","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Interest from State","minors":{"102":"Interest on Loans for Central Plan Schemes","103":"Interest on Loans for Centrally Sponsored Plan","104":"Interest on Loans for Non-Plan Schemes","105":"Interest on Loans for Special Plan Schemes","106":"Interest on Ways and Means Advances","107":"Interest on pre 1984-85 loans","108":"Interest on 1984-89 State Plan Loans consolidated in","109":"Interest on State Plan Loans consolidated in terms of","110":"Interest on Loans under Centrally Sponsored Schemes","111":"Interest on Loans for Special Assistance","112":"Interest on other Loans from State","800":"Miscellaneous interest receipts"}},
        "02":{"name":"Interest from Union","minors":{"102":"Interest on loans for Central Plan Schemes","103":"Interest on Loans for Centrally Sponsored Plan","104":"Interest on Loans for Non-Plan Schemes","105":"Interest on Loans for Special Plan Schemes","106":"Interest on Loans under Centrally Sponsored Schemes","107":"Interest on Loans for Special Assistance","108":"Interest on other Loans from Union Territory (with","800":"Miscellaneous Interest receipts"}},
        "03":{"name":"Other Interest receipts of","minors":{"102":"Interest from Posts and Telegraphs","103":"Interest from Departmental Commercial Undertakings","107":"Interest from Cultivators","108":"Interest from Port Trusts","109":"Interest from other parties","110":"Interest realized on investment of Cash balances","111":"Interest from Advances to Foreign Governments","113":"Premium arising out of market Stabilization Scheme","114":"Interest arising out of market Stabilization Scheme","115":"Interest on Special Drawing Rights (SDRs) holding","116":"Premium on Market Loans","117":"Interest on Market Loans","118":"Interest on Loans to Government Servants","119":"Interest on Loans to International Financial","190":"Interest from Public Sector and other Undertakings","191":"Interest from Local Bodies","195":"Interest from Co-operative Societies","800":"Other Receipts"}},
        "04":{"name":"Interest Receipts of State/","minors":{"107":"Interest from Cultivators","110":"Interest realised on investment of Cash balances","116":"Premium on Market Loans","117":"Interest on Market Loans","118":"Interest on Loans to Government Servants","190":"Interest from Public Sector and other Undertakings","191":"Interest from Local Bodies","195":"Interest from Co-operative Societies","800":"Other Receipts (9), 5(a)"}}
    }},
    "0050":{"name":"Dividends and Profits","sub_majors":{
        "00":{"name":"General","minors":{"102":"Contributions from Railways","103":"Contributions from Posts and Telegraphs","104":"Contributions in lieu of Taxes on Railway","105":"Contributions towards safety works","106":"Share of surplus profits from the Reserve Bank","107":"Share of profits from Life Insurance","108":"Share of profits from Nationalised Banks","109":"Share of surplus Profits from the Industrial","200":"Dividends from other investments"}},
        "79":{"name":"onwards (for Railways only).","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "0051":{"name":"Public Service Commission","sub_majors":{
        "00":{"name":"General","minors":{"105":"State PSC Examination Fees.","800":"Other Receipts."}}
    }},
    "0055":{"name":"Police","sub_majors":{
        "00":{"name":"General","minors":{"102":"Police supplied to other parties","103":"Fees, Fines and Forfeitures","104":"Receipts under Arms Act","105":"Receipts of state-Head-quarters Police","106":"Delhi Police.","120":"Sashastra Seema Bal","800":"Other Receipts"}}
    }},
    "0056":{"name":"Jails","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "0057":{"name":"Supplies and Disposals","sub_majors":{
        "00":{"name":"General","minors":{"103":"Fees for inspection of stores","104":"Fees for disposal of stores","800":"Other Receipts"}}
    }},
    "0058":{"name":"Stationery and Printing","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "0059":{"name":"Public Works","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Office Buildings 011 Rents","minors":{"102":"Hire Charges of Machinery and Equipment","103":"Recovery of percentage charges","800":"Other Receipts"}},
        "60":{"name":"Other Buildings 103 Recovery of percentage charges","minors":{"800":"Other Receipts"}},
        "80":{"name":"General 011 Rents","minors":{"102":"Hire charges of Machinery and Equipment","103":"Recovery of percentage charges","800":"Other Receipts"}}
    }},
    "0070":{"name":"Other Administrative Services","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Administration of Justice 102 Fines and Forfeitures","minors":{"501":"Services and Service Fees","800":"Other Receipts"}},
        "02":{"name":"Elections 101 Sale proceeds of election forms and documents","minors":{"104":"Fees, Fines and Forfeitures","105":"Contributions to-wards issue of voter identity","800":"Other Receipts"}},
        "60":{"name":"Other Services 101 Receipts from the Central Government for","minors":{"102":"Receipts under Citizenship Act","103":"Receipts under Explosives Act.","104":"Receipts under Wild Life Act","105":"Home Guards","106":"Civil Defence","108":"Marriage Fees","109":"Fire Protection and Control","110":"Fees for Government Audit","111":"Narcotics Control","112":"Emigration Fees","113":"Copyright Fees","114":"Receipts from Motor Garages etc.","115":"Receipts from Guest Houses, Government","116":"Passport Fees","117":"Visa Fees","118":"Receipts under Right to Information Act, 2005","119":"Penalties for Deficiency in Public Services","120":"Inner Line Permit","121":"Grants/Contribution from persons/institutions","800":"Other Receipts"}}
    }},
    "0071":{"name":"Contributions and Recoveries towards Pension and Other Retirement Benefits","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Civil 101 Subscriptions and Contributions","minors":{"800":"Other Receipts or Expenditure"}},
        "02":{"name":"Interest on Government Contribution","minors":{"102":"Navy","103":"Air Force","115":"Return on Government Contribution under"}},
        "03":{"name":"Other Remittances","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "0075":{"name":"Miscellaneous General Services","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "0076":{"name":"Defence Services - Army","sub_majors":{
        "00":{"name":"General","minors":{"101":"Army (including reservists)","102":"Auxiliary Forces","103":"Civilians","104":"Receipts from Works","105":"Military Farms","107":"Ex-Servicemen Contributory Health Scheme","108":"Inspection Organisations","109":"Receipts from Services and Supplies","110":"Stores","111":"Receipts from Cantonments and Defence","112":"Rashtriya Rifles.","800":"Other Receipts"}}
    }},
    "0077":{"name":"Defence Services - Navy","sub_majors":{
        "00":{"name":"General","minors":{"104":"Receipts from Works","109":"Receipts from Services and Supplies","110":"Stores","112":"Joint staff","800":"Other Receipts"}}
    }},
    "0078":{"name":"Defence Services - Air Force","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "0079":{"name":"Defence Services Coordination and Services Directorate of Ordnance","sub_majors":{
        "00":{"name":"General","minors":{"101":"Sale of surplus and obsolete stores","800":"Other receipts"}}
    }},
    "0080":{"name":"Defence Services Research and Development","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other receipts"}}
    }},
    "0081":{"name":"Defence Services HQ IDS and Joint Staff","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"HQ IDS and Joint Staff","minors":{"104":"Receipts from Works","105":"International Logistics Agreement(ILAs)","109":"Receipts from Services and Supplies","110":"Stores","800":"Other Receipts"}}
    }},
    "0202":{"name":"Education Sports Art and Culture","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"General Education (1) 101 Elementary Education","minors":{"800":"Other Receipts or Expenditure"}},
        "02":{"name":"Technical Education (1) 101 Tuitions and other fees","minors":{"800":"Other Receipts"}},
        "03":{"name":"Sports and Youth Services 101 Physical Education-Sports and Youth Welfare","minors":{"800":"Other Receipts"}},
        "04":{"name":"Art and Culture 101 Archives and Museums","minors":{"102":"Public Libraries","103":"Receipts from Cinematograph Films Rules","800":"Other Receipts"}}
    }},
    "0210":{"name":"Medical and Public Health","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Urban Health Services 020 Receipts from Patients for hospital and","minors":{"101":"Receipts from Employees State Insurance","103":"Contribution for Central Government Health","104":"Medical Store Depots","107":"Receipts from Drug Manufacture","800":"Other Receipts"}},
        "02":{"name":"Rural Health Services 101 Receipts/contributions from patients and","minors":{"800":"Other Receipts"}},
        "03":{"name":"Medical Education, 101 Ayurveda","minors":{"102":"Homeopathy","103":"Unani","104":"Siddha","105":"Allopathy","200":"Other Systems"}},
        "04":{"name":"Public Health 102 Sale of Sera/Vaccine","minors":{"104":"Fees and Fines etc.","105":"Receipts from Public Health Laboratories","501":"Services and Service Fees","800":"Other Receipts"}},
        "80":{"name":"General 101 Fees for issue of Certificates under WHO-","minors":{"800":"Other Receipts"}}
    }},
    "0211":{"name":"Family Welfare","sub_majors":{
        "00":{"name":"General","minors":{"101":"Sale of contraceptives","800":"Other Receipts"}}
    }},
    "0215":{"name":"Water Supply and Sanitation","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Water Supply 102 Receipts from Rural water supply schemes","minors":{"103":"Receipts from Urban water supply schemes","104":"Fees, Fines etc.","501":"Services and Service Fees","800":"Other Receipts"}},
        "02":{"name":"Sewerage and Sanitation 103 Receipts from Sewerage Schemes","minors":{"104":"Fees, Fines etc.","501":"Services and Service Fees","800":"Other Receipts"}}
    }},
    "0216":{"name":"Housing","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Government Residential","minors":{"107":"Police Housing","700":"Other Housing"}},
        "02":{"name":"Urban Housing 105 Receipts under The Real Estate (Regulation","minors":{"800":"Other Receipts"}},
        "03":{"name":"Rural Housing 800 Other Receipts","minors":{"800":"Other Receipts or Expenditure"}},
        "80":{"name":"General 800 Other Receipts","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "0217":{"name":"Urban Development","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"State Capital Development (Name of each State capital will be a minor","minors":{"800":"Other Receipts or Expenditure"}},
        "02":{"name":"National Capital Region 191 Receipts from Municipalities/Corporations etc.","minors":{"800":"Other Receipts"}},
        "03":{"name":"Integrated Development of","minors":{"800":"Other Receipts"}},
        "04":{"name":"Slum Area Improvement 191 Receipts from Municipalities etc.","minors":{"800":"Other Receipts"}},
        "60":{"name":"Other Urban Development","minors":{"800":"Other Receipts"}}
    }},
    "0220":{"name":"Information and Publicity","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Films 102 Receipts from Departmentally produced films","minors":{"800":"Other Receipts"}},
        "60":{"name":"Others 105 Receipts from community Radio and T.V. Sets","minors":{"106":"Receipts from advertising and visual Publicity","112":"Employment News","113":"Receipts from other Publications","800":"Other Receipts"}}
    }},
    "0221":{"name":"Broadcasting","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Sound Broadcasting 102 Commercial Services","minors":{"103":"Receipts from Journals","800":"Other Receipts"}},
        "02":{"name":"Television 102 Receipts from Journals","minors":{"103":"Commercial Services","104":"License Fee from DTH operators","800":"Other Receipts"}}
    }},
    "0230":{"name":"Labour and Employment","sub_majors":{
        "00":{"name":"General","minors":{"101":"Receipts under Labour laws","102":"Fees for registration of Trade Unions","103":"Fees for inspection of Steam Boilers","104":"Fees realised under Factory's Act","105":"Examination fees under Mines Act","106":"Fees under Contract Labour (Regulation and","800":"Other Receipts"}}
    }},
    "0235":{"name":"Social Security and Welfare","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Rehabilitation 101 Dandakaranaya Development Scheme","minors":{"102":"Relief and Rehabilitation of Displaced persons","200":"Other Rehabilitation Schemes","800":"Other Receipts"}},
        "60":{"name":"Other Social Security and 105 Government Employees Insurance","minors":{"106":"Receipts from Correctional Homes","800":"Other Receipts"}}
    }},
    "0250":{"name":"Other Social Services","sub_majors":{
        "00":{"name":"General","minors":{"101":"Nutrition","102":"Welfare of Scheduled Castes, Scheduled Tribes","104":"Receipts of unclaimed deposits specified under","800":"Other Receipts"}}
    }},
    "0401":{"name":"Crop Husbandry","sub_majors":{
        "00":{"name":"General","minors":{"103":"Seeds","104":"Receipts from Agricultural Farms","105":"Sale of manures and fertilisers","107":"Receipts from Plant Protection Services","108":"Receipts from Commercial crops","110":"Grants from I.C.A.R.","119":"Receipts from Horticulture and Vegetable","120":"Sale, hire and services of agricultural","121":"Receipts from Agriculture Insurance","800":"Other Receipts"}}
    }},
    "0403":{"name":"Animal Husbandry","sub_majors":{
        "00":{"name":"General","minors":{"102":"Receipts from Cattle and Buffalo development","103":"Receipts from Poultry development","104":"Receipts from Sheep and Wool development","105":"Receipts from Piggery development","106":"Receipts from Fodder and Feed development","108":"Receipts from other live stock development","110":"Grants From Indian Council of Agricultural","501":"Services and Service Fees","800":"Other receipts"}}
    }},
    "0404":{"name":"Dairy Development","sub_majors":{
        "00":{"name":"General","minors":{"110":"Grants from I.C.A.R.","800":"Other Receipts"}}
    }},
    "0405":{"name":"Fisheries","sub_majors":{
        "00":{"name":"General","minors":{"011":"Rents","102":"Licence Fees, Fines etc.","103":"Sale of fish, fish seeds etc.","110":"Grants from I.C.A.R.","501":"Services and service fees","800":"Other Receipts"}}
    }},
    "0406":{"name":"Forestry and Wild Life","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Forestry 101 Sale of timber and other forest produce","minors":{"102":"Receipts from social and farm forestries","103":"Receipts from environmental forestry","104":"Receipts from Forest Plantations","110":"Grants from I.C.A.R.","112":"Rosin and Turpentine Factories","800":"Other Receipts"}},
        "02":{"name":"Environmental Forestry","minors":{"112":"Public Gardens","800":"Other Receipts"}}
    }},
    "0407":{"name":"Plantations","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Tea 015 Cess","minors":{"800":"Other Receipts"}},
        "02":{"name":"Coffee 015 Cess","minors":{"800":"Other Receipts"}},
        "03":{"name":"Rubber 015 Cess","minors":{"800":"Other Receipts"}},
        "04":{"name":"Spices 015 Cess","minors":{"800":"Other Receipts"}},
        "60":{"name":"Others 533 Jute","minors":{"811":"Coconuts","813":"Cashew","822":"Cinchona","829":"Areca nut","830":"Tobacco"}}
    }},
    "0408":{"name":"Food Storage and Warehousing","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "0415":{"name":"Agricultural Research and Education","sub_majors":{
        "00":{"name":"General","minors":{"003":"Receipts from Training","103":"Receipts from Agriculture research Stations","104":"Receipts from Agricultural Education."}}
    }},
    "0425":{"name":"Co-operation","sub_majors":{
        "00":{"name":"General","minors":{"101":"Audit Fees","800":"Other Receipts"}}
    }},
    "0435":{"name":"Other Agricultural Programmes","sub_majors":{
        "00":{"name":"General","minors":{"102":"Fees for quality control grading of Agricultural","104":"Soil and Water Conservation","501":"Services and Service Fees","800":"Other Receipts"}}
    }},
    "0506":{"name":"Land Reforms","sub_majors":{
        "00":{"name":"General","minors":{"101":"Receipts from regulations/consolidations of","103":"Receipts from maintenance of land Records","800":"Other Receipts"}}
    }},
    "0515":{"name":"Other Rural Development Programmes","sub_majors":{
        "00":{"name":"General","minors":{"101":"Receipts under Panchayati Raj Acts","102":"Receipts from community development","800":"Other Receipts"}}
    }},
    "0551":{"name":"Hill Areas","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Western Ghats","minors":{"800":"Other Receipts or Expenditure"}},
        "60":{"name":"Other Hill Areas","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "0552":{"name":"North Eastern Areas","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "0575":{"name":"Other Special Areas Programmes","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Dangs District","minors":{"800":"Other Receipts or Expenditure"}},
        "02":{"name":"Backward Areas","minors":{"800":"Other Receipts or Expenditure"}},
        "03":{"name":"Tribal Areas","minors":{"800":"Other Receipts or Expenditure"}},
        "04":{"name":"Ladakh Autonomous Hill","minors":{"800":"Other Receipts or Expenditure"}},
        "05":{"name":"Jharkhand Area Autonomous","minors":{"800":"Other Receipts or Expenditure"}},
        "06":{"name":"Border Area Development","minors":{"800":"Other Receipts or Expenditure"}},
        "60":{"name":"Others","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "0700":{"name":"Major Irrigation","sub_majors":{
        "00":{"name":"General","minors":{"101":"Sale of water for irrigation purposes","102":"Sale of water for domestic purposes","103":"Sale of water for other purposes","104":"Sale proceeds from canal plantations","105":"Navigation receipts","106":"Water Power","107":"Workshop Receipts","108":"Indirect Receipts","109":"Owner Rate","110":"Other items","800":"Other Receipts"}},
        "80":{"name":"General","minors":{"800":"Other Receipts"}}
    }},
    "0701":{"name":"Medium Irrigation","sub_majors":{
        "00":{"name":"General","minors":{"101":"Sale of water for irrigation purposes","102":"Sale of water for domestic purposes","103":"Sale of water for other purposes","104":"Sale proceeds from canal plantations","105":"Navigation receipts","106":"Water Power","107":"Workshop Receipts","108":"Indirect Receipts","109":"Owner Rate","110":"Other items","800":"Other Receipts"}},
        "80":{"name":"General","minors":{"800":"Other Receipts"}}
    }},
    "0702":{"name":"Minor Irrigation","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Surface Water 101 Receipts from water tanks","minors":{"102":"Receipts from lift irrigation Schemes","103":"Receipts from diversion schemes","800":"Other Receipts"}},
        "02":{"name":"Groundwater 101 Receipts from tube wells","minors":{"800":"Other Receipts"}},
        "03":{"name":"Command Area (Each Command Area Development Authority","minors":{"800":"Other Receipts"}},
        "04":{"name":"Flood Control 101 Anti sea erosion Project","minors":{"102":"Flood Control Project","103":"Drainage Project","800":"Other Receipts"}},
        "80":{"name":"General 800 Other Receipts","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "0801":{"name":"Power","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Hydel Generation Each Scheme will be a minor head","minors":{"800":"Other Receipts"}},
        "02":{"name":"Thermal power Each Scheme will be a minor head","minors":{"800":"Other Receipts"}},
        "03":{"name":"Nuclear Power Each Scheme will be a minor head","minors":{"800":"Other Receipts"}},
        "04":{"name":"Diesel/Gas Power Each Scheme will be a minor head","minors":{"800":"Other Receipts"}},
        "05":{"name":"Transmission & Each Scheme will be a minor head (1)","minors":{"104":"Receipts towards Power System Development","800":"Other Receipts"}},
        "06":{"name":"Rural Electrification","minors":{"800":"Other Receipts"}},
        "80":{"name":"General","minors":{"800":"Other Receipts"}}
    }},
    "0802":{"name":"Petroleum","sub_majors":{
        "00":{"name":"General","minors":{"101":"Cess on indigenous crude oil","102":"Profit petroleum","103":"Royalties","104":"Receipts under the Petroleum Act","105":"Contribution towards redemption/servicing of","106":"Licence Fee and Mining Lease Rent","107":"Production Level Payment","108":"Commercial Discovery Bonus","109":"Revenue Share","800":"Other Receipts"}}
    }},
    "0803":{"name":"Coal and Lignite","sub_majors":{
        "00":{"name":"General","minors":{"101":"Coal concession Fees","102":"Coal Royalties","103":"Receipts from auction of Coal Blocks","800":"Other Receipts"}}
    }},
    "0810":{"name":"Non Conventional Sources of Energy","sub_majors":{
        "00":{"name":"General","minors":{"101":"Bio-Energy","102":"Solar","103":"Wind","800":"Others"}}
    }},
    "0851":{"name":"Village and Small Industries","sub_majors":{
        "00":{"name":"General","minors":{"102":"Small Scale Industries","103":"Handloom Industries","104":"Handicrafts Industries","105":"Khadi and Village Industries","106":"Coir Industries","107":"Sericulture Industries","108":"Power loom Industries","200":"Other Village Industries","800":"Other Receipts"}}
    }},
    "0852":{"name":"Industries","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Iron and Steel Industries 101 Mining","minors":{"800":"Other Receipts or Expenditure"}},
        "02":{"name":"Cement and Non-Metallic","minors":{"800":"Other Receipts or Expenditure"}},
        "03":{"name":"Fertilizer Industries 004 Research and Development","minors":{"101":"Fertilizers","800":"Other Receipts"}},
        "04":{"name":"Petrochemical Industries","minors":{"800":"Other Receipts or Expenditure"}},
        "05":{"name":"Chemical and 206 Drugs and Pharmaceuticals","minors":{"800":"Other Receipts or Expenditure"}},
        "06":{"name":"Engineering Industries 101 Other Industrial Machinery Industries","minors":{"102":"Transport Equipment Industries","103":"Other Engineering Industries","203":"Electrical Engineering Industries"}},
        "07":{"name":"Telecommunication and","minors":{"202":"Electronics","800":"Other Receipts"}},
        "08":{"name":"Consumer Industries 201 Sugar","minors":{"202":"Textiles","204":"Drugs and Pharmaceuticals","205":"Leather","215":"Paper and Newsprint","600":"Others"}},
        "09":{"name":"Atomic Energy Industries 101 Isotopes","minors":{"103":"Thorium Extraction","106":"Waste Treatment Facilities","201":"Atomic Mineral Development","202":"Nuclear Fuel Complex","203":"Fuel Reprocessing","204":"Heavy Water Plant","208":"Rare Earth Development","800":"Other Receipts"}},
        "80":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "0853":{"name":"Non-ferrous Mining and Metallurgical Industries","sub_majors":{
        "00":{"name":"General","minors":{"101":"Geological Survey of India","102":"Major Mineral Concession Fees and Rents","103":"Receipts under the Carbide of Calcium","104":"Mines Department","105":"National Mineral Exploration Trust","106":"Non-Mineral Sairat Sources","107":"Minor Mineral Concession Fees and Rents","108":"Major Mineral Royalties","109":"Minor Mineral Royalties","800":"Other Receipts"}}
    }},
    "0875":{"name":"Other Industries","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Opium and Alkaloid 107 Ghazipur Opium Factory","minors":{"108":"Neemuch Opium Factory","109":"Ghazipur Alkaloid Works Factory","110":"Neemuch Alkaloid Works","800":"Other Receipts"}},
        "02":{"name":"Other Industries 102 Licence fees","minors":{"103":"Fines and Penalties","105":"Receipts of each Departmental Commercial","501":"Services and Service Fees","800":"Other Receipts"}},
        "03":{"name":"Development of Backward","minors":{"800":"Other Receipts or Expenditure"}},
        "60":{"name":"Others 800 Other Receipts","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "1001":{"name":"Indian Railways Miscellaneous Receipts","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Commercial Lines 102 Subsidy from General Revenues towards","minors":{"103":"Government share of Surplus Profits from","104":"Sale of Land-Subsidised Companies","105":"Railway Recruitment Board","107":"Safety Surcharge (towards Special Railway","108":"Surcharge on Mumbai Suburban Passenger","115":"Return on Government Contribution under","200":"Miscellaneous Receipts"}},
        "02":{"name":"Strategic Lines 102 Subsidy from General Revenues towards","minors":{"103":"Government share of Surplus Profits from","104":"Sale of Land-Subsidised Companies","107":"Safety Surcharge (towards Special Railway","115":"Return on Government Contribution under","200":"Miscellaneous Receipts"}},
        "80":{"name":"General 115 Return on Government Contribution under","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "1002":{"name":"Indian Railways Commercial Lines Revenue Receipts","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Coaching Earnings 101 Passengers","minors":{"800":"Other Receipts or Expenditure"}},
        "02":{"name":"Goods Earnings 102 Fuel","minors":{"103":"General Merchandise","104":"Military Traffic","105":"Live Stock","106":"Railway materials other than coal and coke","107":"Miscellaneous Goods Earnings","108":"Gross earnings from Road Services","900":"Deduct-Refunds"}},
        "03":{"name":"Sundry Other Earnings 011 Rents and Tolls","minors":{"101":"Electric Telegraph earnings","102":"Receipts from Catering Department","103":"Overhead Charges and profits recovered on","104":"Sale proceeds of unclaimed and damaged","105":"Sale proceeds of Grass and trees on the line","106":"Sale proceeds of unserviceable revenue scrap","701":"Miscellaneous","900":"Deduct-Refunds"}},
        "04":{"name":"Suspense","minors":{"101":"Traffic Account","102":"Demands recoverable","200":"Other Railways"}}
    }},
    "1003":{"name":"Indian Railways Strategic Lines Revenue Receipts","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Coaching Earnings 101 Passengers","minors":{"800":"Other Receipts or Expenditure"}},
        "02":{"name":"Goods Earnings 102 Fuel","minors":{"103":"General Merchandise","104":"Military Traffic","105":"Live Stock","106":"Railway materials other than Coal and Coke","107":"Miscellaneous Goods Earnings","108":"Gross Earnings from Road Services","900":"Deduct-Refunds"}},
        "03":{"name":"Sundry other Earnings 011 Rents and Tolls","minors":{"101":"Electric Telegraph Earnings","102":"Receipts from Catering Department","103":"Overhead charges and profits recovered on","105":"Sales proceeds of Grass and trees on the lines","106":"Sales proceeds of Unserviceable revenue scrap","107":"Reimbursement of Operating Loss on Strategic","701":"Miscellaneous","900":"Deduct-Refunds"}},
        "04":{"name":"Suspense 101 Traffic Account","minors":{"102":"Demands recoverable"}},
        "60":{"name":"Other Railways","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "1051":{"name":"Ports and Light Houses","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Major Ports 101 Receipts from ferry services","minors":{"102":"Receipts from Welfare Organisations","103":"Registration and other fees","104":"Receipts from Port Operations","800":"Other Receipts"}},
        "02":{"name":"Minor Ports 101 Receipts from Ferry Services","minors":{"102":"Receipts from Welfare Organisations","103":"Registration and other Fees","104":"Receipts from Ports Operations","800":"Other receipts"}},
        "03":{"name":"Light Houses and","minors":{"102":"Contributions","800":"Other Receipts"}},
        "80":{"name":"General 800 Other Receipts","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "1052":{"name":"Shipping","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Overseas Shipping 101 Survey fees","minors":{"102":"Registration and other fees","103":"Receipts from Shipping services","800":"Other Receipts"}},
        "02":{"name":"Coastal Shipping 101 Survey Fees","minors":{"102":"Registration and other fees","103":"Receipts from Shipping services","800":"Other Receipts"}},
        "80":{"name":"General 800 Other Receipts","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "1053":{"name":"Civil Aviation","sub_majors":{
        "00":{"name":"General","minors":{"101":"Concession Fee","501":"Services and Service Fees","800":"Other Receipts"}}
    }},
    "1054":{"name":"Roads and Bridges","sub_majors":{
        "00":{"name":"General","minors":{"101":"National High Ways Permanent Bridges","102":"Tolls on Roads","800":"Other Receipts"}}
    }},
    "1055":{"name":"Road Transport","sub_majors":{
        "00":{"name":"General","minors":{"101":"Receipts under Rail Road Coordination","800":"Other Receipts"}}
    }},
    "1056":{"name":"Inland Water Transport","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "1075":{"name":"Other Transport Services","sub_majors":{
        "00":{"name":"General","minors":{"101":"Receipts from River Training Works","800":"Other Receipts"}}
    }},
    "1201":{"name":"Postal Receipts","sub_majors":{
        "00":{"name":"General","minors":{"101":"Sale of Postal Stamps","102":"Commission on Money Orders and","104":"Sale of Pass Port Fee Stamps","105":"Sale of Central Recruitment Fee Stamps","106":"Sale of Passport Application Forms","107":"Sale of UPSC Forms","108":"Service Charges on Sale and Cancellation of","115":"Return on Government Contribution under","200":"Other Services and Service Fees","201":"Net Receipt from other postal","202":"Commission From India Post Payment Bank","800":"Other Receipts (1) (5)","901":"Deduct - Net payments to other Postal"}}
    }},
    "1225":{"name":"Telecommunication Receipts","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Telephones (Urban) 101 Rent and Call Charges","minors":{"102":"Rent on Telephone wires, circuits and","103":"Receipts from Mahanagar Telephone Nigam","104":"Interest on loan component of the value of","105":"Dividend on equity component of the value of","106":"Data Network","200":"Other Services and Service Fees","201":"Net Receipts from other Telephone","799":"Suspense","800":"Other Receipts (1)","901":"Deduct - Net payments to other Telephone"}},
        "02":{"name":"Telephones (Rural) 101 Rent and Call Charges","minors":{"200":"Other Services and Service Fees","799":"Suspense","800":"Other Receipts (1)"}},
        "03":{"name":"Telegraphs 101 Telegrams","minors":{"102":"Telex","103":"Rent of telegraph wires and circuits leased","104":"Receipts from Mahanagar Telephone Nigam","200":"Other Services and Service Fees","201":"Net - Receipt from other telegraph","202":"Net Receipt from other Radio Companies","203":"Foreign traffic exchange adjustment","799":"Suspense","800":"Other Receipts (1)","901":"Deduct - Net payments to other Telegraph","902":"Deduct - Net payments to other Radio"}},
        "04":{"name":"Registration Fees from","minors":{"102":"Telex","103":"Leased Telecommunication Services."}},
        "05":{"name":"Telecommunication","minors":{"102":"Wireless Receipts","103":"Receipts under Universal Service Obligation","104":"Spectrum Auction","800":"Other Receipts","900":"Deduct Refunds"}}
    }},
    "1275":{"name":"Other Communication Services","sub_majors":{
        "00":{"name":"General","minors":{"103":"Receipts from Wireless Planning and","104":"Telecommunications License Fee","105":"Universal Access levy","208":"Satellite system","800":"Other Receipts"}}
    }},
    "1401":{"name":"Atomic Energy Research","sub_majors":{
        "00":{"name":"General","minors":{"101":"Licence fees","103":"Receipts from Health Schemes","800":"Other Receipts"}}
    }},
    "1425":{"name":"Other Scientific Research","sub_majors":{
        "00":{"name":"General","minors":{"101":"Oceanographic Research","102":"Space Research","103":"National Test House","201":"Survey of India","800":"Other Receipts"}}
    }},
    "1452":{"name":"Tourism","sub_majors":{
        "00":{"name":"General","minors":{"103":"Receipts from Tourists Transport","104":"Promotion and Publicity","105":"Rent and Catering Receipts","800":"Other Receipts"}}
    }},
    "1453":{"name":"Foreign Trade and Export Promotion","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "1456":{"name":"Civil Supplies","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts"}}
    }},
    "1475":{"name":"Other General Economic Services","sub_majors":{
        "00":{"name":"General","minors":{"012":"Statistics","101":"Fees realized under the Monopolies and","102":"Patent Fees","103":"Fees for Registration of Trade Marks","104":"Receipts from certification marking and testing","105":"Regulation of Joint Stock Companies","106":"Fees for stamping weights and measures","107":"Census","108":"Trade Demonstration and publicity","109":"Sale Proceeds of Liquor etc.","110":"Income from Portfolio Management Scheme","112":"Contribution from Railways towards","113":"Limited Liability Partnership","114":"Penalties realised under SEBI Act","115":"Sovereign Gold Bond Scheme, 2015","116":"Gold Monetisation Scheme, 2015","117":"Unit Premium on Unit Trust of India (UTI)","118":"Penalties levied by Insurance Regulatory and","200":"Regulation of other business undertakings","201":"Land Ceilings (Other than agricultural land)","202":"Meteorology","800":"Other receipts"}}
    }},
    "1601":{"name":"Grants-in-aid from Central Government","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Non-Plan Grants 101 Grants under the Constitution (Distribution of","minors":{"800":"Other Receipts or Expenditure"}},
        "02":{"name":"Grants for State/Union","minors":{"800":"Other Receipts or Expenditure"}},
        "03":{"name":"Grants for Central Plan","minors":{"800":"Other Receipts or Expenditure"}},
        "04":{"name":"Grants for Centrally","minors":{"800":"Other Receipts or Expenditure"}},
        "05":{"name":"Grants for Special Plan","minors":{"800":"Other Receipts or Expenditure"}},
        "06":{"name":"Centrally Sponsored Schemes","minors":{"102":"Externally Aided Projects-Grants for Centrally","103":"Grants under proviso to Article 275(1) of the","104":"Grants from Central Road and Infrastructure","105":"Other General Services-Urban Oriented","106":"Central Assistance/Share-II","107":"Waste Land Development Programme"}},
        "07":{"name":"Finance Commission Grants","minors":{"101":"Post Devolution revenue Deficit Grant","102":"Grants for Rural Local Bodies","103":"Grants for Urban Local Bodies","104":"Grants in aid for State Disaster Response Fund","105":"Grant in aid for State Disaster Mitigation Fund","106":"Grants for Health Sector","107":"Grants for Incubation of New Cities","108":"Grants for Shared Municipal Services"}},
        "08":{"name":"Other Transfer/Grants to","minors":{"101":"Grants to Autonomous Councils and areas","102":"Central Pool of Resources for North East","103":"Schemes of North Eastern Council","104":"Grants under proviso to Article 275(1) of the","105":"Grants as advance Assistance for relief on","106":"Grants towards Contribution to National","107":"Grants in lieu of Tax on Railway Passenger","108":"Grants from Central Road and Infrastructure","109":"Grants in lieu of pension contribution","110":"Grants to cover gap in resources","111":"Grants to meet Revenue Deficit","112":"Grants against External Assistance received in","113":"Special Assistance","114":"Compensation for loss of revenue arising out"}}
    }},
    "1605":{"name":"External Grant Assistance","sub_majors":{
        "00":{"name":"General","minors":{"201":"Assistance from Abu Dhabi fund for Arab","202":"Assistance from the Federal Austrian","203":"Assistance from the Government of the","204":"Assistance from the Government of Canada","205":"Assistance from the Government of","206":"Assistance from the Government of Denmark","207":"Assistance from the European Economic","208":"Assistance from the Government of France","209":"Assistance from the Government of Federal","210":"Assistance from the Government of Hungarian","211":"Assistance from the Government of Iraq","212":"Assistance from the Government of Italy","213":"Assistance from the International Development","214":"Assistance from I.F.A.D.","215":"Assistance from International Monetary Fund","216":"Assistance from the International Bank for","217":"Assistance from the Government of Japan","218":"Assistance from Kuwait Fund for Arab","219":"Assistance from the Government of Norway","220":"Assistance from the Government of","221":"Assistance from the O.P.E.C. Special Fund","222":"Assistance from the Government of Polish","223":"Assistance from the Government of Swiss","224":"Assistance from Saudi fund for Development","225":"Assistance from The Government Of United","226":"Assistance from the Agency for International","227":"Assistance from the Government of U.S.A.","228":"Other Miscellaneous assistance from the","229":"Assistance from the Exim bank of U.S.A.","230":"Assistance from the Government of Russian","231":"Assistance from the Government of United","232":"Assistance from the Central Republic of","233":"Assistance from the Government of Sweden","234":"Swedish International Development Agency","235":"Assistance from UN","236":"Assistance from UNDP","237":"Assistance from UNICEF","238":"Assistance from WHO","239":"Assistance from IAEA, Vienna","240":"Assistance from DANIDA","241":"Assistance from New Zealand","242":"Assistance from the Government of Australia","243":"Assistance under Colombo Plan","244":"Assistance from I.L.O.","245":"Assistance from UNFPA","246":"Assistance from International Rice Research","247":"Assistance from Integrated Rural Development","248":"Assistance from International Development","250":"Assistance from Global Drug Facility (GDF)","251":"Assistance from Global Fund to Fight AIDS,"}}
    }},
    "1606":{"name":"Aid Material and Equipment","sub_majors":{
        "00":{"name":"General","minors":{"201":"Assistance from Abu Dhabi fund for Arab","202":"Assistance from the Federal Austrian","203":"Assistance from the Government of the","204":"Assistance from the Government of Canada","205":"Assistance from the Government of","206":"Assistance from the Government of Denmark","207":"Assistance from the European Economic","208":"Assistance from the Government of France","209":"Assistance from the Government of Federal","210":"Assistance from the Government of Hungarian","211":"Assistance from the Government of Iraq","212":"Assistance from the Government of Italy","213":"Assistance from the International Development","214":"Assistance from I.F.A.D.","215":"Assistance from International Monetary Fund","216":"Assistance from the International Bank for","217":"Assistance from the Government of Japan","218":"Assistance from Kuwait Fund for Arab","219":"Assistance from the Government of Norway","220":"Assistance from the Government of","221":"Assistance from the O.P.E.C. Special Fund","222":"Assistance from the Government of Polish","223":"Assistance from the Government of Swiss","224":"Assistance from Saudi fund for Development","225":"Assistance from the Government Of United","226":"Assistance from the Agency for International","227":"Assistance from the Government of U.S.A.","228":"Other miscellaneous assistance from the","229":"Assistance from the Exim Bank of U.S.A.","230":"Assistance from the Government of Russian","231":"Assistance from the Government of United","232":"Assistance from the Central Republic of","233":"Assistance from the Government of Sweden","234":"Swedish International Development Agency","235":"Assistance from UN","236":"Assistance from UNDP","237":"Assistance from UNICEF","238":"Assistance from WHO","239":"Assistance from IAEA, Vienna","240":"Assistance from DANIDA","241":"Assistance from New Zealand","242":"Assistance from the Government of Australia","243":"Assistance under Colombo Plan","244":"Assistance from I.L.O.","245":"Assistance from UNFPA","246":"Assistance from International Rice Research","247":"Assistance from Integrated Rural Development","248":"Assistance from International Development","249":"Assistance from Department for International","250":"Assistance from Global Drug Facility (GDF)","251":"Assistance from Global Fund to Fight AIDS,"}}
    }},
    "1965":{"name":"conflict","sub_majors":{
        "00":{"name":"General","minors":{"109":"Pre-Vocational Training","190":"Loans to Public Sector and Other Undertakings","200":"Other Programmes","800":"Other Loans","193":"Loans to Voluntary Organisations"}},
        "03":{"name":"National Social Assistance","minors":{"101":"National Old Age Pension Scheme.","102":"National Family Benefit Scheme.","103":"National Maternity Benefit Scheme."}},
        "04":{"name":"Debt Relief for Farmers","minors":{"101":"Debt Relief/Waiver of Agricultural Loans"}},
        "60":{"name":"Other Social Security and","minors":{"101":"Personal Accident Insurance Scheme for poor","111":"Government’s contribution towards waiver of","200":"Other Programmes","800":"Other Loans"}}
    }},
    "1969":{"name":"as a social security measures to provide for the repairs or reconstruction of","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "1983":{"name":"which are transferred by State Bank of India Bombay and State Bank of","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "2011":{"name":"Parliament State and Union Territory Legislatures","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Parliament","minors":{"101":"Lok Sabha","102":"Lok Sabha Secretariat","103":"Pay and Accounts Office - Lok Sabha","104":"Rajya Sabha","105":"Rajya Sabha Secretariat","106":"Pay and Accounts Office - Rajya Sabha"}},
        "02":{"name":"State/Union Territory","minors":{"101":"Legislative Assembly","102":"Legislative Council","103":"Legislative Secretariat","104":"Legislator's Hostel","800":"Other expenditure"}}
    }},
    "2012":{"name":"President Vice-President Governor Administrator of Union Territories","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"President","minors":{"090":"Secretariat","101":"Emoluments and allowances of the President","103":"Household Establishment","104":"Sumptuary Allowances","106":"Entertainment Expenses","107":"Expenditure from Contract Allowance","108":"Tour Expenses","110":"State Conveyance and Motor Cars","800":"Other Expenditure"}},
        "02":{"name":"Vice President","minors":{"090":"Secretariat","102":"Discretionary Grants","800":"Other Expenditure"}},
        "03":{"name":"Governor/Administrator","minors":{"090":"Secretariat","101":"Emoluments and allowances of the","102":"Discretionary Grants","103":"Household Establishment","104":"Sumptuary Allowances","105":"Medical Facilities","106":"Entertainment Expenses","107":"Expenditure from Contract Allowance","108":"Tour Expenses","110":"State Conveyance and Motor Cars","111":"Chief Commissioners","800":"Other Expenditure"}}
    }},
    "2013":{"name":"Council of Ministers","sub_majors":{
        "00":{"name":"General","minors":{"101":"Salary of Ministers and Deputy Ministers","102":"Sumptuary and other Allowances","104":"Entertainment and Hospitality Expenses","105":"Discretionary grant by Ministers","106":"Cabinet Secretariat","107":"Prime Minister's Office","108":"Tour Expenses","800":"Other Expenditure"}}
    }},
    "2014":{"name":"Administration of Justice","sub_majors":{
        "00":{"name":"General","minors":{"101":"Supreme Court","102":"High Courts","103":"Special Courts","104":"Judicial Commissioners (Union Territories)","105":"Civil and Session Courts","106":"Small Causes Courts","107":"Presidency Magistrate's Courts","108":"Criminal Courts","109":"Coroners' Courts","110":"Administrators General and Official Trustees","111":"Official Assignees","112":"Official Receivers","113":"Sheriffs and Reporters","114":"Legal Advisers and Counsels","115":"Central Administrative Tribunal","116":"State Administrative Tribunals","117":"Family Courts","118":"Computerization of District and Sub-ordinate","119":"Legal Aid Services","120":"E-courts","800":"Other Expenditure"}}
    }},
    "2015":{"name":"Elections","sub_majors":{
        "00":{"name":"General","minors":{"101":"Election Commission","102":"Electoral Officers","103":"Preparation and Printing of Electoral rolls","104":"Charges for conduct of elections for Lok Sabha","105":"Charges for conduct of elections to","106":"Charges for conduct of elections to State/Union","107":"Election Tribunals","108":"Issue of Photo Identity - Cards to Voters","109":"Charges for conduct of election to","110":"Delimitation Commission","111":"Electronic Voting Machines","800":"Other Expenditure"}}
    }},
    "2016":{"name":"Audit","sub_majors":{
        "00":{"name":"General","minors":{"101":"Comptroller and Auditor General of India","102":"Indian Audit and Accounts Department"}},
        "01":{"name":"Civil Audit Offices","minors":{"800":"Other Receipts or Expenditure"}},
        "02":{"name":"Civil Accounts Offices","minors":{"800":"Other Receipts or Expenditure"}},
        "03":{"name":"Training Institutes","minors":{"800":"Other Receipts or Expenditure"}},
        "04":{"name":"Post &Telecommunications Audit Offices","minors":{"800":"Other Receipts or Expenditure"}},
        "05":{"name":"Railway Audit Offices","minors":{"800":"Other Receipts or Expenditure"}},
        "06":{"name":"Defence Audit Offices","minors":{"800":"Other Receipts or Expenditure"}},
        "07":{"name":"Commercial Audit Offices","minors":{"800":"Other Receipts or Expenditure"}},
        "08":{"name":"Overseas Audit Offices","minors":{"800":"Other Receipts or Expenditure"}},
        "09":{"name":"Centralised Procurement","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "2020":{"name":"Collection of Taxes on Income and Expenditure","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "2029":{"name":"Land Revenue","sub_majors":{
        "00":{"name":"General","minors":{"001":"Direction and Administration","101":"Collection Charges","102":"Survey and Settlement Operations","103":"Land Records","104":"Management of Government Estates","105":"Management of Ex-Zamindari Estates","800":"Other Expenditure"}}
    }},
    "2030":{"name":"Stamps and Registration","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Stamps-Judicial","minors":{"001":"Direction and Administration","101":"Cost of Stamps","102":"Expenses on Sale of Stamps"}},
        "02":{"name":"Stamps-Non-judicial","minors":{"001":"Direction and Administration","101":"Cost of Stamps","102":"Expenses on Sale of Stamps"}},
        "03":{"name":"Registration","minors":{"001":"Direction and Administration"}}
    }},
    "2031":{"name":"Collection of Taxes on Wealth Securities Transaction Tax and Other Taxes","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "2035":{"name":"Collection of Other Taxes on Property and Capital Transactions","sub_majors":{
        "00":{"name":"General","minors":{"101":"Taxes on Immovable Property other than"}}
    }},
    "2037":{"name":"Customs","sub_majors":{
        "00":{"name":"General","minors":{"001":"Direction and Administration","101":"Collection Charges","102":"Purchase of Opium etc.","108":"Interest on refunds","109":"Remission of Duties and Taxes on Exported","110":"Rebate on State and Central Taxes and Levies","111":"Rebate under Merchandise Export from India","112":"Rebate under Service Exports from India","113":"Rebate/Incentive under Target Plus Scheme","114":"Rebate under Other Schemes","800":"Other Expenditure","104":"Purchase of Liquor and Spirits"}}
    }},
    "2038":{"name":"Union Excise Duties","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "2039":{"name":"State Excise","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "2040":{"name":"Taxes on Sales Trade etc.","sub_majors":{
        "00":{"name":"General","minors":{"001":"Direction and Administration","101":"Collection Charges","800":"Other expenditure"}}
    }},
    "2041":{"name":"Taxes on Vehicles","sub_majors":{
        "00":{"name":"General","minors":{"001":"Direction and Administration","101":"Collection Charges","102":"Inspection of Motor Vehicles","800":"Other Expenditure"}}
    }},
    "2042":{"name":"Collection Charges under CGST and IGST","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "2043":{"name":"Collection Charges under State Goods and Services Tax","sub_majors":{
        "00":{"name":"General","minors":{"001":"Direction and Administration","101":"Collection Charges","102":"Interest paid on delayed Refunds of SGST","800":"Other Expenditure"}}
    }},
    "2044":{"name":"Collection Charges under Union Territory Goods and Services Tax","sub_majors":{
        "00":{"name":"General","minors":{"001":"Direction and Administration","101":"Collection Charge","102":"Interest Paid on delayed Refunds of UTGST","800":"Other Expenditure"}}
    }},
    "2045":{"name":"Other Taxes and Duties on Commodities and Services","sub_majors":{
        "00":{"name":"General","minors":{"101":"Collection Charges-Entertainment Tax","102":"Collection Charges-Betting Tax","103":"Collection Charges-Electricity Duty","104":"Collection Charges-Taxes on Goods and","105":"Collection Charges - Services Tax.","200":"Collection Charges - Other Taxes and"}}
    }},
    "2046":{"name":"Currency Coinage and Mint","sub_majors":{
        "00":{"name":"General","minors":{"101":"Currency Note press","102":"Bank Note Press","103":"Security Paper Mill","104":"Loss on Coinage","105":"Cost of one Rupee note forms","107":"Mint","108":"Silver Refinery","800":"Other expenditure"}}
    }},
    "2047":{"name":"Other Fiscal Services","sub_majors":{
        "00":{"name":"General","minors":{"101":"Regulation of Foreign Exchange","102":"Smugglers and Foreign exchange","103":"Promotion of Small Savings","104":"Additional Emoluments (Compulsory Deposit)","105":"India Security Press, Nasik","106":"State Stamps Depot","107":"Security Printing Press, Hyderabad","108":"Customs Excise and Service Tax Appellate","109":"Prevention of Money Laundering Act, 2002","110":"Goods & Services Tax Network (GSTN):","111":"Goods and Service Tax Appellate Tribunal","800":"Other expenditure"}}
    }},
    "2048":{"name":"Appropriation for reduction or avoidance of Debt","sub_majors":{
        "00":{"name":"General","minors":{"101":"Sinking Funds","200":"Other Appropriations"}}
    }},
    "2049":{"name":"Interest Payments","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Interest on Internal Debt.","minors":{"101":"Interest on Market Loans","102":"Discount on Loans","103":"Interest on Treasury Bills and connected","107":"Interest on Special Securities issued to the","108":"Interest on 182 Days-Treasury Bills","110":"Interest on 364-Days-Treasury Bills.","111":"Interest on Gold Bonds, 1998","112":"Interest on 10% Relief Bonds, 1993","113":"Discount on Zero Coupon Bonds, 1999","114":"Interest on 12.08% Government of India","115":"Interest on Ways & Means Advances from","116":"Interest on 14 Day Treasury Bills (11).","117":"Interest on 28 Day Treasury Bills.","118":"Interest on Marketable Securities issued in","121":"Interest on Investment in Special Central","122":"Interest on Investment in Special Central","123":"Interest on Special Securities issued to","125":"Interest on Special Central Government","126":"Interest paid on Market Stabilization Scheme","127":"Discount allowed on Market Stabilization","128":"Discount on Cash Management Bills","129":"Interest on Sovereign Gold Bond Scheme,","130":"Interest on Gold Monetisation Scheme, 2015","131":"Interest on Special Drawing Facility on 91","132":"Interest on Recapitalisation Bonds-Public","133":"Interest on Recapitalisation Bonds-Other","134":"Interest on Sovereign Green Bonds","200":"Interest on Other Internal Debts","305":"Management of Debt"}},
        "02":{"name":"Interest on External","minors":{"102":"Discount on Loans","201":"Interest on Loans from Abu Dhabi fund for","202":"Interest on Loans from the Federal Austrian","203":"Interest on Loans from the Government of the","204":"Interest on Loans from the Government of","205":"Interest on Loans from the Government of","206":"Interest on Loans from the Government of","207":"Interest on Loans from the European Economic","208":"Interest on Loans from the Government of","209":"Interest on Loans from the Government of","210":"Interest on Loans from the Government of","211":"Interest on Loans from the Government of Iraq","212":"Interest on Loans from the Government of Italy","213":"Interest on Loans from the International","214":"Interest on Loans from I.F.A.D.","215":"Interest on Loans from International Monetary","216":"Interest on Loans from the International Bank","217":"Interest on Loans from the Government of","218":"Interest on Loans from Kuwait fund for Arab","219":"Interest on Loans from the Govt. of Norway","220":"Interest on Loans from the Government of","221":"Interest on Loans from the O.P.E.C. Special","222":"Interest on Loans from the Government of","223":"Interest on Loans from the Government of","224":"Interest on Loans from Saudi Fund for","225":"Interest on Loans from the Government Of","226":"Interest on Loans from the Agency for","227":"Interest on Loans from the Government of","228":"Interest on other miscellaneous Loans from the","229":"Interest on Loans from the Exim Bank of","230":"Interest on Loans from the Government of","231":"Interest on Loans from the Government of","232":"Interest on Loans from the Republic of","233":"Interest on loans from the Govt. of Sweden","234":"Interest on loans from Swedish Int.","235":"Interest on loans from UN","236":"Interest on loans from UNDP","237":"Interest on loans from UNICEF","238":"Interest on loans from WHO","239":"Interest on loans from IAEA, Vienna","240":"Interest on loans from DANIDA","241":"Interest on loans from New Zealand","242":"Interest on loans from the Govt. of Australia","243":"Interest on loans under Colombo Plan","244":"Interest on loans from I.L.O.","245":"Interest on loans from UNFPA","246":"Interest on loans from International Rice","247":"Interest on loans from Integrated Rural","248":"Interest on loans from International","249":"Interest on Loans from Asian Development","250":"Interest on Loans from Government of Spain.","252":"Interest on Loans from European Investment","253":"Interest on Loans from New Development","254":"Interest on Loans from Asian Infrastructure","255":"Interest on Loans from Government of Korea","305":"Management of Debt"}},
        "03":{"name":"Interest on Small Savings","minors":{"104":"Interest on State Provident Funds","106":"Incentive Bonus to Provident Fund Subscribers","107":"Interest on Trusts and Endowment","108":"Interest on Insurance and Pension Fund","109":"Interest on Special Deposits and Accounts","110":"Bonus on Field Deposits","111":"Interest on Other Deposits and Accounts","115":"Interest on Other Savings Deposits","116":"Interest on Other Savings Certificates","117":"Interest on Defined Contribution Pension","118":"Interest on Agniveer Corpus Fund-Sewa Nidhi"}},
        "04":{"name":"Interest on Loans and","minors":{"101":"Interest on Loans for State/Union Territory","102":"Interest on Loans for Central Plan Schemes","103":"Interest on Loans for Centrally sponsored Plan","104":"Interest on Loans for Non-Plan Schemes","105":"Interest on Loans for Special Plan Schemes","106":"Interest on Ways and Means Advances","107":"Interest on Pre-1984-85 Loans","108":"Interest on 1984-89 State Plan Loans","109":"Interest on State Plan Loans consolidated in","110":"Interest on Loans under Centrally Sponsored","111":"Interest on Loans for Special Assistance","112":"Interest on other Loans for State/Union"}},
        "05":{"name":"Interest on Reserve Funds","minors":{"101":"Interest on Depreciation Renewal Reserve","102":"Interest on Revenue Reserve Funds","103":"Interest on Railway Development Fund","104":"Interest on Capital Reserve Fund (Posts &","105":"Interest on General and other Reserve Funds"}},
        "60":{"name":"Interest on Other","minors":{"101":"Interest on Deposits","102":"Interest on Advance Deposit Scheme for giving","103":"Interest on Deposits for Leased","104":"Interest on Advance Deposit Scheme for giving","105":"Interest on deposits of SBI under NRI Bonds","106":"Interest on Petroleum Bonds","107":"Interest on Special Securities issued to Food","108":"Interest on Special Securities issued to Oil","109":"Interest on Special Bonds Issued to Fertilizers","110":"Interest on SBI Right Issue 8.35% Special","111":"Interest on Special Securities issued against","701":"Miscellaneous"}}
    }},
    "2051":{"name":"Public Service Commission","sub_majors":{
        "00":{"name":"General","minors":{"101":"Union Public Service Commission","102":"State Public Service Commission","103":"Staff Selection Commission"}}
    }},
    "2052":{"name":"Secretariat General Services","sub_majors":{
        "00":{"name":"General","minors":{"090":"Secretariat","091":"Attached Offices","092":"Other Offices","099":"Board of Revenue"}}
    }},
    "2053":{"name":"District Administration","sub_majors":{
        "00":{"name":"General","minors":{"093":"District Establishments","094":"Other Establishments","101":"Commissioners","102":"Court of Wards","800":"Other expenditure"}}
    }},
    "2054":{"name":"Treasury and Accounts Administration","sub_majors":{
        "00":{"name":"General","minors":{"003":"Training","095":"Directorate of Accounts and Treasuries","096":"Pay and Accounts Offices","097":"Treasury Establishment","098":"Local Fund Audit","800":"Other expenditure"}}
    }},
    "2055":{"name":"Police","sub_majors":{
        "00":{"name":"General","minors":{"001":"Direction and Administration","003":"Education and Training","004":"Research","101":"Criminal Investigation and Vigilance","102":"Central Reserve Police","103":"Assam Rifles","104":"Special Police","105":"Border Security Force","106":"National Security Guard","107":"Industrial security Force","108":"State Headquarters Police","109":"District Police","110":"Village Police","111":"Railway Police","112":"Harbour Police","113":"Welfare of Police Personnel","114":"Wireless and Computers","115":"Modernisation of Police Force","116":"Forensic Science","117":"Internal Security","118":"Special Protection Group","119":"Delhi Police","120":"Sashastra Seema Bal","121":"Border Management","122":"Jammu & Kashmir Police"}}
    }},
    "2056":{"name":"Jails","sub_majors":{
        "00":{"name":"General","minors":{"001":"Direction and Administration","101":"Jails","102":"Jail Manufactures","800":"Other Expenditure"}}
    }},
    "2057":{"name":"Supplies and Disposals","sub_majors":{
        "00":{"name":"General","minors":{"101":"Purchase","102":"Inspection","103":"Disposals","800":"Other expenditure"}}
    }},
    "2058":{"name":"Stationery and Printing","sub_majors":{
        "00":{"name":"General","minors":{"001":"Direction and Administration","101":"Purchase and Supply of Stationery Stores","102":"Printing, Storage and Distribution of Forms","103":"Government Presses","104":"Cost of printing by Other Sources","105":"Government Publications","800":"Other expenditure"}}
    }},
    "2059":{"name":"Public Works","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Office Buildings","minors":{"051":"Construction (1)","052":"Machinery and Equipment","053":"Maintenance and Repairs (4)","103":"Furnishings","104":"Lease Charges","799":"Suspense","800":"Other Expenditure"}},
        "60":{"name":"Other Buildings","minors":{"051":"Construction (1)","052":"Machinery and Equipment","053":"Maintenance and Repairs (4)","103":"Furnishings","104":"Lease Charges","799":"Suspense","800":"Other Expenditure"}},
        "80":{"name":"General","minors":{"001":"Direction and Administration","003":"Training","004":"Planning and Research","051":"Construction (1)","052":"Machinery and Equipment","053":"Maintenance and Repairs","103":"Furnishings","104":"Lease Charges","105":"Public Works Workshops","799":"Suspense","800":"Other expenditure"}}
    }},
    "2061":{"name":"External Affairs","sub_majors":{
        "00":{"name":"General","minors":{"003":"Training","101":"Embassies and Missions","103":"Special Diplomatic Expenditure","104":"International Conference/Meetings","105":"Pass-port and Emigration","106":"Entertainment Charges","188":"Assistance to Autonomous Bodies and Other","800":"Other Expenditure"}}
    }},
    "2062":{"name":"Vigilance","sub_majors":{
        "00":{"name":"General","minors":{"101":"Central Vigilance Commission","102":"Lokpal","103":"Lokayukta/Up-Lokayukta","104":"Vigilance Commission of State/UT","105":"Other Vigilance Agencies"}}
    }},
    "2070":{"name":"Other Administrative Services","sub_majors":{
        "00":{"name":"General","minors":{"003":"Training","101":"Metropolitan Council","102":"Pradesh Councils","103":"Zonal Councils","105":"Commissions, Committees & Tribunals","106":"Civil Defence","107":"Home Guards","108":"Fire Protection and Control","109":"Intelligence Bureau","110":"National Investigation Agency","112":"Rent Control","113":"Narcotics Control","114":"Purchase and Maintenance of transport","115":"Guest Houses, Government Hostels etc.","116":"Bureau of Immigration","117":"Explosives","118":"Administration of Citizenship Act.","119":"Official Languages","120":"Payment to States/Union Territories for","800":"Other expenditure"}}
    }},
    "2071":{"name":"Pensions and Other Retirement Benefits","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Civil","minors":{"101":"Superannuation and Retirement Allowances","102":"Commuted value of Pensions","103":"Compassionate allowance","104":"Gratuities","105":"Family Pensions","106":"Pensionary charges in respect of High Court","107":"Contributions to Pensions and Gratuities","108":"Contributions to Provident Funds","109":"Pensions to Employees of State aided","110":"Pensions of Employees of Local Bodies","111":"Pensions to legislators","112":"Equated payment of sterling pension","113":"Equated payment on account of Capital outlay","114":"Pensions and other Retirement Benefits of","115":"Leave Encashment Benefits","116":"Ex-gratia payments arising out of Special VRS","117":"Government Contribution for Defined","118":"Medical Treatment of CGHS Pensioners","119":"Payment of Service Charges to National","120":"Pensionary Charges in respect of","121":"Government Contribution for Defined","200":"Other Pensions","800":"Other expenditure"}},
        "02":{"name":"Defence","minors":{"101":"Army","102":"Navy (9 )","103":"Air Force","104":"Pensions paid through Public Sector Banks","105":"Defence Civilian Pension (9),","117":"Government Contribution for Defined","121":"Government Contribution for Defined"}}
    }},
    "2075":{"name":"Miscellaneous General Services","sub_majors":{
        "00":{"name":"General","minors":{"101":"Pension in lieu of resumed Jagirs, Lands.","102":"Pre-partition payments","103":"State Lotteries","104":"Pensions and awards in consideration of","106":"Management of Properties acquired under","107":"Management of immovable properties acquired","108":"Canteen Stores Department","109":"Loans to State Governments Written Off in","110":"Loans to State Governments Written off in","111":"Repayments of Loans by State Governments","112":"Loans to State Governments written-off in","113":"Loans to State Governments written off in","791":"Loss by Exchange","800":"Other expenditure"}}
    }},
    "2076":{"name":"Defence Services Army","sub_majors":{
        "00":{"name":"General","minors":{"101":"Army Personnel (including Reservists)","103":"Auxiliary Forces","104":"Civilians","105":"Transportation.","106":"Military Farms","107":"Ex-Servicemen Contributory Health Scheme","109":"Inspection Organisation","110":"Stores","111":"Works","112":"Rashtriya Rifles.","113":"National Cadet Corps.","114":"Agnipath Scheme","115":"Spectrum Charges","800":"Other expenditure"}}
    }},
    "2077":{"name":"Defence Services Navy","sub_majors":{
        "00":{"name":"General","minors":{"101":"Navy","102":"Navy Reservists","104":"Civilians","105":"Transportation","106":"Repairs and Refits","110":"Stores","111":"Works","112":"Joint Staff","114":"Agnipath Scheme","115":"Spectrum Charges","800":"Other expenditure"}}
    }},
    "2078":{"name":"Defence Services Air Force","sub_majors":{
        "00":{"name":"General","minors":{"101":"Air Force","102":"Reserve and Auxiliary Services","104":"Civilians","105":"Transportations","110":"Stores","111":"Works","114":"Agnipath Scheme","115":"Spectrum Charges","200":"Special Projects","800":"Other expenditure"}}
    }},
    "2079":{"name":"Defence Services Coordination and Services Directorate of Ordnance","sub_majors":{
        "00":{"name":"General","minors":{"001":"Direction and Administration","004":"Research and Development","053":"Maintenance - Machinery and Equipment","054":"Manufacture","105":"Transportation","106":"Renewals and Replacements","110":"Stores","111":"Works","800":"Other Expenditure","901":"Deduct-Recoveries for supply made to - Army","902":"Deduct-Recoveries for supply made to - Navy","903":"Deduct-Recoveries for supply made to - Air","904":"Deduct-Recoveries from other Departments"}}
    }},
    "2080":{"name":"Defence Services Research and Development","sub_majors":{
        "00":{"name":"General","minors":{"004":"Research / Research Development","101":"Service Personnel","102":"Civilians","105":"Transportation","110":"Stores","111":"Works","800":"Other Expenditure"}}
    }},
    "2081":{"name":"Defence Services HQ IDS and Joint Staff","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"HQ IDS and Joint Staff","minors":{"101":"Pay and allowances of Service Personnel","104":"Pay and allowances of Civilians","105":"Transportation","106":"Repairs and Refits","110":"Stores","111":"Works","800":"Other Expenditure","911":"Deduct -Recoveries of over payments"}}
    }},
    "2202":{"name":"General Education","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Elementary","minors":{"001":"Direction and Administration","052":"Equipment","053":"Maintenance of Buildings","101":"Government Primary Schools","102":"Assistance to Non-Government Primary","103":"Assistance to Local Bodies for Primary","104":"Inspection","105":"Non-Formal Education","106":"Teachers and other Services","107":"Teachers Training","108":"Text Books","109":"Scholarships and Incentives","110":"Examinations","111":"Sarva Shiksha Abhiyan","112":"Pradahan Mantri Poshan Shakti Nirman (PM","113":"Samagra Shiksha","800":"Other expenditure"}},
        "02":{"name":"Secondary","minors":{"001":"Direction and Administration","004":"Research and Training","052":"Equipments","053":"Maintenance of Buildings","101":"Inspection","103":"Non-formal Education","104":"Teachers and Other Services","105":"Teachers Training","106":"Text Books","107":"Scholarships","108":"Examinations","109":"Government Secondary Schools","110":"Assistance to Non-Govt. Secondary Schools","113":"Samagra Shiksha","191":"Assistance to Local Bodies for Secondary","800":"Other expenditure"}},
        "03":{"name":"University and Higher","minors":{"102":"Assistance to Universities","103":"Government Colleges and Institutes","104":"Assistance to Non-Government Colleges and","105":"Faculty Development Programme","106":"Text Books Development","107":"Scholarships","112":"Institutes of higher learning","113":"Interest subsidy on Education loan to bright &","800":"Other expenditure"}},
        "04":{"name":"Adult Education","minors":{"001":"Direction and Administration","101":"Grants to Voluntary Organisations","102":"Shramik Vidya Peeths","103":"Rural Functional Literacy Programmes","200":"Other Adult Education Programmes","800":"Other expenditure"}},
        "05":{"name":"Language Development","minors":{"001":"Direction and Administration","102":"Promotion of Modern Indian Languages and","103":"Sanskrit Education","200":"Other Languages Education","800":"Other expenditure"}},
        "80":{"name":"General","minors":{"001":"Direction and Administration","003":"Training","004":"Research","107":"Scholarships","108":"Examinations","798":"International Co-operation","800":"Other expenditure"}}
    }},
    "2203":{"name":"Technical Education","sub_majors":{
        "00":{"name":"General","minors":{"001":"Direction and Administration","003":"Training","004":"Research","101":"Inspection","102":"Assistance to Universities for Technical","103":"Technical Schools","104":"Assistance to Non-Government Technical","105":"Polytechnics","106":"Book Promotion","107":"Scholarships","108":"Examinations","112":"Engineering/Technical Colleges and","800":"Other expenditure"}}
    }},
    "2204":{"name":"Sports and Youth Services","sub_majors":{
        "00":{"name":"General","minors":{"001":"Direction and Administration","101":"Physical Education","102":"Youth Welfare Programmes for Students","103":"Youth Welfare Programmes for Non","104":"Sports and Games","800":"Other expenditure"}}
    }},
    "2205":{"name":"Art and Culture","sub_majors":{
        "00":{"name":"General","minors":{"001":"Direction and Administration","101":"Fine Arts Education","102":"Promotion of Arts and Culture","103":"Archaeology","104":"Archives","105":"Public Libraries","106":"Archaeological Survey","107":"Museums","108":"Anthropological Survey","109":"Certification of Cinematographic Films for","800":"Other expenditure"}}
    }},
    "2210":{"name":"Medical and Public Health","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Urban Health Services-","minors":{"800":"Other Receipts or Expenditure"}},
        "02":{"name":"Urban Health Services-","minors":{"800":"Other Receipts or Expenditure"}},
        "03":{"name":"Rural Health Services-","minors":{"800":"Other Receipts or Expenditure"}},
        "04":{"name":"Rural Health Services-","minors":{"800":"Other Receipts or Expenditure"}},
        "05":{"name":"Medical Education,","minors":{"800":"Other Receipts or Expenditure"}},
        "06":{"name":"Public Health","minors":{"001":"Direction and Administration","003":"Training","101":"Prevention and Control of diseases","102":"Prevention of food adulteration","104":"Drug Control","106":"Manufacture of Sera/Vaccine","107":"Public Health Laboratories","112":"Public Health Education","113":"Public Health Publicity","200":"Other Systems","800":"Other expenditure"}},
        "80":{"name":"General","minors":{"004":"Health Statistics & Evaluation","101":"Ayushman Bharat-Pradhan Mantri Jan Arogya","798":"International Co-operation","800":"Other expenditure"}}
    }},
    "2211":{"name":"Family Welfare","sub_majors":{
        "00":{"name":"General","minors":{"001":"Direction and Administration","003":"Training","004":"Research and Evaluation","101":"Rural Family Welfare Services","102":"Urban Family Welfare Services","103":"Maternity and Child Health","104":"Transport","105":"Compensation","106":"Mass Education","108":"Selected area Programmes (including India","109":"Reproductive and Child Health Programme","190":"Assistance to Public sector and other","200":"Other Services and Supplies","798":"International Co-operation","800":"Other expenditure"}}
    }},
    "2215":{"name":"Water Supply and Sanitation","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Water Supply","minors":{"001":"Direction and Administration","003":"Training","004":"Research","005":"Survey and Investigation","052":"Machinery and Equipment","101":"Urban water Supply Programmes","102":"Rural water supply Programmes","190":"Assistance to Public Sector and other","191":"Assistance to Local Bodies, Municipalities etc.","799":"Suspense","800":"Other expenditure"}},
        "02":{"name":"Sewerage and Sanitation","minors":{"001":"Direction and Administration","003":"Training","004":"Research","005":"Survey and Investigation","052":"Machinery and Equipment","105":"Sanitation Services","106":"Prevention of Air and Water Pollution","107":"Sewerage Services","191":"Assistance to Local Bodies, Municipalities etc.","800":"Other expenditure"}},
        "80":{"name":"General","minors":{"188":"Assistance to Autonomous Bodies"}}
    }},
    "2216":{"name":"Housing","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "02":{"name":"Urban Housing","minors":{"103":"Assistance to Housing Boards","104":"Housing Co-operatives","105":"Releases under The Real Estate (Regulation","190":"Assistance to Public Sector and Other","800":"Other expenditure"}},
        "03":{"name":"Rural Housing","minors":{"102":"Provision of house site to the landless","103":"Assistance to Housing Boards","104":"Housing Co-operatives","105":"Indira Awaas Yojana","190":"Assistance to Public Sector and Other","800":"Other expenditure"}},
        "04":{"name":"Bombay Building Repairs","minors":{"001":"Direction and Administration","051":"Construction","052":"Machinery and Equipment","053":"Maintenance and Repairs","799":"Suspense","800":"Other expenditure"}},
        "05":{"name":"General Pool","minors":{"001":"Direction and Administration","052":"Machinery and Equipment","053":"Maintenance and Repairs","799":"Suspense","800":"Other expenditure"}},
        "06":{"name":"Police Housing","minors":{"001":"Direction and Administration","052":"Machinery and Equipment","053":"Maintenance and Repairs","799":"Suspense","800":"Other expenditure"}},
        "07":{"name":"Other Housing","minors":{"001":"Direction and Administration","052":"Machinery and Equipment","053":"Maintenance and Repairs","799":"Suspense","800":"Other expenditure"}},
        "80":{"name":"General","minors":{"001":"Direction and Administration","003":"Training","052":"Machinery and Equipment","101":"Building Planning and Research","103":"Assistance to Housing Boards, Corporations","190":"Assistance to Public Sector and Other","800":"Other expenditure"}}
    }},
    "2217":{"name":"Urban Development","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"State Capital","minors":{"001":"Direction and Administration","051":"Construction","052":"Machinery and Equipment","053":"Maintenance and Repairs","190":"Assistance to Public Sector and Other","191":"Assistance to Local Bodies Corporations,","800":"Other expenditure"}},
        "02":{"name":"National Capital Region","minors":{"001":"Direction and Administration","051":"Construction","052":"Machinery and Equipment","053":"Maintenance and Repairs","191":"Assistance to Local bodies Corporations,","800":"Other expenditure"}},
        "03":{"name":"Integrated Development","minors":{"001":"Direction and Administration","051":"Construction","052":"Machinery and Equipment","053":"Maintenance and Repairs","191":"Assistance to Local bodies Corporations,","800":"Other expenditure"}},
        "04":{"name":"Slum Area Improvement","minors":{"001":"Direction and Administration","051":"Construction","052":"Machinery and Equipment","053":"Maintenance and Repairs","191":"Assistance to Local Bodies Corporations,","800":"Other expenditure"}},
        "05":{"name":"Other Urban","minors":{"001":"Direction and Administration","051":"Construction","052":"Machinery and Equipment","053":"Maintenance and Repairs","191":"Assistance to Local Bodies Corporations,","800":"Other expenditure"}},
        "80":{"name":"General","minors":{"001":"Direction and Administration","003":"Training","004":"Research","191":"Assistance to Local Bodies, Corporations,","800":"Other expenditure"}}
    }},
    "2220":{"name":"Information and Publicity","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Films","minors":{"001":"Direction and Administration","003":"Training","004":"Research","105":"Production of films","800":"Other expenditure"}},
        "60":{"name":"Others","minors":{"001":"Direction and Administration","003":"Research and Training in mass Communication","101":"Advertising and visual Publicity","102":"Information Centres","103":"Press Information Services","105":"Registration of Newspapers","106":"Field Publicity","107":"Song and Drama Services","109":"Photo Services","110":"Publications","111":"Community Radio and Television","112":"Employment News","113":"Monitoring Services","800":"Other expenditure"}}
    }},
    "2221":{"name":"Broadcasting","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Sound Broadcasting","minors":{"001":"Direction and Administration","003":"Research and Training","013":"Operation and Maintenance","102":"Commercial Services","103":"Renewals and Replacements","104":"Programme Services","105":"News Services","106":"Listeners' Research","107":"External Services","108":"Journals","109":"Planning and Development","799":"Suspense","800":"Other expenditure"}},
        "02":{"name":"Television","minors":{"001":"Direction and Administration","003":"Research and Training","013":"Operation and Maintenance","102":"Commercial Services","103":"Renewals and Replacements","104":"Programme Services","105":"News Services","106":"Listeners' Research","108":"Journals","109":"Planning and Development","799":"Suspense","800":"Other expenditure"}},
        "80":{"name":"General","minors":{"001":"Direction and Administration","003":"Training","004":"Research and Development","101":"Satellite Systems","102":"Grants to Prasar Bharti","800":"Other expenditure"}}
    }},
    "2225":{"name":"Welfare of Scheduled Castes Scheduled Tribes Other Backward Classes and Minorities","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Welfare of Scheduled","minors":{"102":"Economic Development","190":"Assistance to Public Sector and Other","277":"Education","282":"Health","283":"Housing","793":"Special Central Assistance for Scheduled"}},
        "02":{"name":"Welfare of Scheduled","minors":{"001":"Direction and Administration","102":"Economic Development","190":"Assistance to Public Sector and Other","277":"Education","282":"Health","283":"Housing","794":"Special Central Assistance for Tribal sub-Plan","800":"Other expenditure"}},
        "03":{"name":"Welfare of Backward","minors":{"001":"Direction and Administration","102":"Economic Development","190":"Assistance to Public Sector and Other","277":"Education","282":"Health","283":"Housing","800":"Other expenditure"}},
        "04":{"name":"Welfare of Minorities","minors":{"001":"Direction and Administration","102":"Economic Development","103":"Subsidy for Operation of Haj Charter","104":"Subsidy for Special Operations","190":"Assistance to Public Sector and Other","277":"Education","282":"Health","283":"Housing","800":"Other expenditure"}},
        "80":{"name":"General","minors":{"001":"Direction and Administration","101":"Welfare of de-notified and other nomadic","102":"Aid to voluntary Organisations","190":"Assistance to Public Sector and Other","800":"Other expenditure"}}
    }},
    "2230":{"name":"Labour Employment and Skill Development","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Labour(1) 001 Direction and Administration","minors":{"004":"Research and Statistics","101":"Industrial Relations","102":"Working Conditions and Safety","103":"General Labour Welfare","104":"Coal-Mines Labour Welfare","105":"Mica Mines Labour Welfare","106":"Iron/Manganese/Chrome Ore Mines Labour","107":"Limestone and Dolomite Mines Labour","108":"Dock Labour Welfare","109":"Beedi Workers Welfare","110":"Cine Workers Welfare","111":"Social Security for labour","112":"Rehabilitation of Bonded labour","113":"Improvements in Working Conditions of","114":"Welfare of emigrant labour","115":"Rural Labour","116":"Welfare schemes for Fishermen","195":"Assistance to Labour Cooperatives","277":"Education","798":"International Co-operation","800":"Other expenditure"}},
        "02":{"name":"Employment Service","minors":{"001":"Direction and Administration","004":"Research, Survey and Statistics","101":"Employment Services","102":"Assistance to the Urban poor","800":"Other expenditure"}},
        "03":{"name":"Training","minors":{"001":"Direction and Administration","003":"Training of Craftsmen & Supervisors","004":"Research and Statistics","101":"Industrial Training Institutes","102":"Apprenticeship Training","800":"Other expenditure"}}
    }},
    "2235":{"name":"Social Security and Welfare","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Rehabilitation (1) 001 Direction and Administration","minors":{"101":"Dandakamaya Development Scheme","102":"Displaced persons from former West Pakistan","103":"Displaced persons from former East Pakistan","105":"Repatriates from Sri Lanka","108":"Migrants from Pak-held Territories of Jammu","109":"Development of Andaman and Nicobar Islands","110":"Tibetan Refugees","112":"Relief and Rehabilitation of persons affected by","140":"Rehabilitation of repatriates from other","200":"Other Relief Measures","202":"Other Rehabilitation Schemes","800":"Other expenditure"}},
        "02":{"name":"Social Welfare","minors":{"001":"Direction and Administration","101":"Welfare of handicapped","102":"Child Welfare","103":"Women's Welfare","104":"Welfare of aged, infirm and destitute","105":"Prohibition","106":"Correctional Services","107":"Assistance to Voluntary Organisations","108":"Ex-gratia payments to Indian Nationals for"}}
    }},
    "2236":{"name":"Nutrition","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Production of Nutritious","minors":{"101":"Production of Nutritious Beverages","102":"Fortifications of foods","190":"Assistance to Public Sector and Other","800":"Other expenditure"}},
        "02":{"name":"Distribution of nutritious","minors":{"101":"Special Nutrition programmes","102":"Mid-day Meals","800":"Other expenditure"}},
        "80":{"name":"General","minors":{"001":"Direction and Administration","004":"Research & Development","101":"Diet surveys and Nutrition planning","102":"Nutrition education and extension","103":"Statistics and evaluation","800":"Other expenditure"}}
    }},
    "2245":{"name":"Relief on account of Natural Calamities","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Drought","minors":{"101":"Gratuitous Relief","102":"Drinking Water Supply","103":"Special Nutrition","104":"Supply of Fodder","105":"Veterinary Care","282":"Public Health","800":"Other expenditure","901":"Deduct-Amount met from Natural Calamities","902":"Deduct-Amount met from the Famine Relief"}},
        "02":{"name":"Floods, Cyclones etc. 101 Gratuitous Relief","minors":{"102":"Drinking Water Supply","104":"Supply of Fodder","105":"Veterinary care","106":"Repairs and restoration of damaged roads and","107":"Repairs and restoration of damaged","108":"Repairs and Restoration of damaged","109":"Repairs and restoration of damaged water","110":"Assistance for repairs and restoration of","111":"Ex-gratia payments to bereaved families","112":"Evacuation of population","113":"Assistance for repairs/reconstruction of Houses","114":"Assistance to Farmers for purchase of","115":"Assistance to Farmers to clear sand/silt/salinity","116":"Assistance to Farmers for repairs of damaged","117":"Assistance to Farmers for purchase of live","118":"Assistance for repairs/replacement of damaged","119":"Assistance to artisans for repairs/replacement","120":"Assistance to owners of salt works","121":"Afforestation","122":"Repairs and restoration of damaged irrigation","193":"Assistance to Local bodies and other non-","282":"Public Health"}},
        "03":{"name":"Unspent Margin Money 101 Transfers to Reserve funds and Deposit","minors":{"800":"Other Receipts or Expenditure"}},
        "04":{"name":"Famine Relief Fund 101 Transfers to Reserve Funds and Deposit","minors":{"800":"Other Receipts or Expenditure"}},
        "05":{"name":"State Disaster Response 101 Transfer to Reserve Funds and Deposit","minors":{"901":"Deduct - Amount met from State Disaster"}},
        "06":{"name":"Earthquake 101 Gratuitous Relief","minors":{"102":"Drinking Water Supply","104":"Supply of Fodder","105":"Veterinary Care","106":"Repairs and restoration of damaged roads and","107":"Repairs and restoration of damaged","108":"Repairs and restoration of damaged","109":"Repairs and restoration of damaged water","110":"Assistance for repairs and restoration of","111":"Ex-gratia payments to bereaved families","112":"Evacuation of population","113":"Assistance for repairs / reconstruction of","114":"Assistance to farmers for purchase of","115":"Assistance to farmers to clear sand/silt/salinity","116":"Assistance to farmers for repairs of damaged","117":"Assistance to farmers for purchase of livestock","118":"Assistance for repairs/replacement of damaged","119":"Assistance to artisans for repairs / replacement","120":"Assistance to owners of salt works","121":"Afforestation","122":"Repairs and restoration of damaged irrigation","123":"Public Health","901":"Deduct- Amount met from State Disaster"}},
        "07":{"name":"Disaster Management 101 Disaster Mitigation","minors":{"800":"Other Receipts or Expenditure"}},
        "08":{"name":"State Disaster Mitigation 101 Disaster Mitigation","minors":{"800":"Other Receipts or Expenditure"}},
        "80":{"name":"General 001 Direction and Administration","minors":{"101":"Centre for Training in disaster preparedness","102":"Management of Natural Disasters, Contingency","103":"Assistance to States from National Disaster","800":"Other expenditure"}}
    }},
    "2250":{"name":"Other Social Services","sub_majors":{
        "00":{"name":"General","minors":{"101":"Donations for Charitable purposes","102":"Administration of Religious and Charitable","103":"Upkeep of Shrines, Temples etc.","104":"Payment to Institutions against refund of","105":"Payment of Interest to Institutions on","800":"Other expenditure"}}
    }},
    "2251":{"name":"Secretariat Social Services","sub_majors":{
        "00":{"name":"General","minors":{"090":"Secretariat","091":"Attached Offices","092":"Other Offices"}}
    }},
    "2401":{"name":"Crop Husbandry","sub_majors":{
        "00":{"name":"General","minors":{"001":"Direction and Administration","102":"Food grain crops","103":"Seeds","104":"Agricultural Farms","105":"Manures and Fertilisers","106":"Import of Fertilizers","107":"Plant Protection","108":"Commercial Crops","109":"Extension and Farmers' Training","110":"Crop Insurance","111":"Agricultural Economics and Statistics","112":"Development of Pulses","113":"Agricultural Engineering","114":"Development of Oil Seeds","115":"Scheme of Small/Marginal farmers and","119":"Horticulture and Vegetable Crops","129":"Issue of Special Bonds to Fertilizers","130":"Farmers’ Income Support","131":"Technological Advancement","195":"Assistance to Farming Cooperation","798":"International Co-operation","800":"Other expenditure"}}
    }},
    "2402":{"name":"Soil and Water Conservation","sub_majors":{
        "00":{"name":"General","minors":{"001":"Direction and Administration","101":"Soil Survey and Testing","102":"Soil Conservation (1)","103":"Land reclamation and Development","109":"Extension and Training","800":"Other expenditure"}}
    }},
    "2403":{"name":"Animal Husbandry","sub_majors":{
        "00":{"name":"General","minors":{"001":"Direction and Administration","101":"Veterinary Services and Animal Health","102":"Cattle and Buffalo Development","103":"Poultry Development","104":"Sheep and Wool Development","105":"Piggery Development","106":"Other Live Stock Development","107":"Fodder and Feed Development","108":"Insurance of Live Stock and Poultry","109":"Extension and Training","111":"Meat Processing","113":"Administrative Investigation and Statistics","195":"Assistance to Animal Husbandry Cooperatives","800":"Other expenditure"}}
    }},
    "2404":{"name":"Dairy Development","sub_majors":{
        "00":{"name":"General","minors":{"001":"Direction and Administration","102":"Dairy Development Projects","109":"Extension and Training","191":"Assistance to Cooperatives and other","800":"Other expenditure"}}
    }},
    "2405":{"name":"Fisheries","sub_majors":{
        "00":{"name":"General","minors":{"001":"Direction and Administration","101":"Inland fisheries","102":"Esturine / Brackish water Fisheries","103":"Marine Fisheries","105":"Processing, Preservation and Marketing","109":"Extension and Training","110":"Mechanisation and improvement of Fish Crafts","120":"Fisheries Cooperatives","121":"Welfare Schemes for Fishermen","190":"Assistance to Public Sector and Other","195":"Assistance to Shipping Credit and Investment","800":"Other expenditure"}}
    }},
    "2406":{"name":"Forestry and Wild Life","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Forestry","minors":{"001":"Direction and Administration","003":"Education and Training","004":"Research","005":"Survey and Utilization of Forest Resources","013":"Statistics","070":"Communications and Buildings","101":"Forest Conservation, Development and","102":"Social and Farm Forestry","105":"Forest Produce","110":"Expenditure on management of Ex- Zamindari","111":"Departmental working of Forest Coupes and","112":"Resin and Turpentine Factories","190":"Assistance to Public Sector and Other","800":"Other expenditure"}},
        "02":{"name":"Environmental Forestry","minors":{"110":"Wild Life Preservation","111":"Zoological Park","112":"Public Gardens","798":"International Co-operation","800":"Other expenditure"}},
        "04":{"name":"Afforestation and Ecology","minors":{"101":"National Afforestation and Ecology Development","102":"National Compensatory Afforestation (NCA)","103":"State Compensatory Afforestation (SCA)"}}
    }},
    "2407":{"name":"Plantations","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Tea","minors":{"015":"Payment against collection of Cess","016":"Subsidy for re-plantation","800":"Other expenditure"}},
        "02":{"name":"Coffee","minors":{"015":"Payment against collection of Cess","016":"Subsidies for Plantation","800":"Other expenditure"}},
        "03":{"name":"Rubber","minors":{"015":"Payments against collection of Cess","800":"Other expenditure"}},
        "04":{"name":"Spices","minors":{"015":"Payments against collection of Cess","800":"Other expenditure"}},
        "60":{"name":"Others","minors":{"533":"Jute","811":"Coconuts","813":"Cashew","822":"Cinchona","829":"Areca nut","830":"Tobacco"}}
    }},
    "2408":{"name":"Food Storage and Warehousing","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Food","minors":{"001":"Direction and Administration","003":"Training","004":"Research and evaluation","101":"Procurement and Supply","102":"Food Subsidies","103":"Food Processing","190":"Assistance to Public Sector and Other","195":"Assistance to Co-operatives","798":"International Co-operation","800":"Other expenditure"}},
        "02":{"name":"Storage and","minors":{"001":"Direction and Administration","003":"Training","004":"Research and Evaluation","101":"Rural Godowns Programme","103":"Assistance to Warehousing Development and","190":"Assistance to Public Sector and Other","195":"Assistance to Co-operatives","800":"Other expenditure"}}
    }},
    "2415":{"name":"Agricultural Research and Education","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Crop Husbandry","minors":{"800":"Other Receipts or Expenditure"}},
        "02":{"name":"Soil and Water","minors":{"800":"Other Receipts or Expenditure"}},
        "03":{"name":"Animal Husbandry","minors":{"800":"Other Receipts or Expenditure"}},
        "04":{"name":"Dairy Development","minors":{"800":"Other Receipts or Expenditure"}},
        "05":{"name":"Fisheries","minors":{"001":"Direction and Administration","004":"Research","120":"Assistance to other Institutions","150":"Assistance to I.C.A.R","277":"Education","800":"Other expenditure"}},
        "06":{"name":"Forestry","minors":{"001":"Direction and Administration","004":"Research","120":"Assistance to other Institutions","150":"Assistance to I.C.A.R","277":"Education","800":"Other expenditure"}},
        "07":{"name":"Plantations","minors":{"001":"Direction and Administration","004":"Research","120":"Assistance to other Institutions","150":"Assistance to I.C.A.R","277":"Education","800":"Other expenditure"}},
        "80":{"name":"General 001 Direction and Administration","minors":{"004":"Research","013":"Statistics","120":"Assistance to other Institutions","150":"Assistance to I.C.A.R.","277":"Education","800":"Other expenditure"}}
    }},
    "2416":{"name":"Agricultural Financial Institutions","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "2425":{"name":"Co-operation","sub_majors":{
        "00":{"name":"General","minors":{"001":"Direction and Administration","003":"Training","004":"Research and Evaluation","101":"Audit of Co-operatives","105":"Information and Publicity","106":"Assistance to multipurpose rural co-operatives","107":"Assistance to credit co-operatives","108":"Assistance to other co-operatives","109":"Agriculture Credit Stabilisation fund","190":"Assistance to Public Sector and Other","277":"Cooperative Education","800":"Other expenditure"}}
    }},
    "2435":{"name":"Other Agricultural Programmes","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Marketing and quality","minors":{"101":"Marketing facilities","102":"Grading and quality control facilities","190":"Assistance to Public Sector and Other","800":"Other expenditure"}},
        "60":{"name":"Others","minors":{"101":"Scheme for Debt relief to farmers.","103":"Special Initiatives for development of"}}
    }},
    "2501":{"name":"Special Programmes for Rural Development","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "02":{"name":"Draught Prone Areas","minors":{"001":"Direction and Administration","101":"Minor Irrigation","102":"Afforestation","103":"Pasture Development","307":"Soil and water conservation","310":"Animal Husbandry and Dairying","800":"Other expenditure"}},
        "03":{"name":"Desert Development","minors":{"001":"Direction and Administration","101":"Minor Irrigation","102":"Afforestation","307":"Soil and water conservation","310":"Animal Husbandry and Dairying","800":"Other expenditure"}},
        "04":{"name":"Integrated Rural Energy","minors":{"101":"Development of Design and Approach for Area","105":"Project Implementation","109":"Monitoring"}},
        "05":{"name":"Waste Land Development 101 National Waste Land Development Programme","minors":{"800":"Other Receipts or Expenditure"}},
        "06":{"name":"Self Employment","minors":{"102":"National Rural Livelihood Mission","800":"Other Expenditure"}}
    }},
    "2505":{"name":"Rural Employment","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"National Programmes 702 Jawahar Gram Samridhi Yojana'","minors":{"800":"Other Receipts or Expenditure"}},
        "02":{"name":"Rural Employment 101 National Rural Employment Guarantee","minors":{"800":"Other Receipts or Expenditure"}},
        "60":{"name":"Other programmes Each Programme like employment guarantee","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "2506":{"name":"Land Reforms","sub_majors":{
        "00":{"name":"General","minors":{"001":"Direction and Administration","012":"Statistics and Evaluation","101":"Regulation of Land Holding and Tenancy","102":"Consolidation of Holdings","103":"Maintenance of Land Records","104":"Assistance to allottees of surplus Land","800":"Other expenditure"}}
    }},
    "2515":{"name":"Other Rural Development Programmes","sub_majors":{
        "00":{"name":"General","minors":{"001":"Direction and Administration","003":"Training","004":"Research","101":"Panchayati Raj","102":"Community Development","103":"Dry land Development Programme","104":"DRDA Administration","105":"Public Cooperation","106":"Provision of Urban Amenities in Rural Areas","800":"Other expenditure"}}
    }},
    "2551":{"name":"Hill Areas","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Western Chats","minors":{"800":"Other Receipts or Expenditure"}},
        "60":{"name":"Other Hill Areas","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "2552":{"name":"North Eastern Areas","sub_majors":{
        "00":{"name":"General","minors":{"101":"Contribution to Central Resource Pool for"}}
    }},
    "2553":{"name":"MPs Local Area Development Scheme","sub_majors":{
        "00":{"name":"General","minors":{"101":"Assistance to District Rural Development","102":"Assistance to Local Bodies."}}
    }},
    "2575":{"name":"Other Special Areas Programmes","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Dangs District","minors":{"800":"Other Receipts or Expenditure"}},
        "02":{"name":"Backward Areas","minors":{"800":"Other Receipts or Expenditure"}},
        "04":{"name":"Ladakh Autonomous Hill","minors":{"800":"Other Receipts or Expenditure"}},
        "05":{"name":"Jharkhand Area Autonomous","minors":{"800":"Other Receipts or Expenditure"}},
        "06":{"name":"Border Area Development","minors":{"800":"Other Receipts or Expenditure"}},
        "60":{"name":"Others","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "2700":{"name":"Major Irrigation","sub_majors":{
        "00":{"name":"General","minors":{"001":"Direction and Administration","052":"Machinery and Equipment","101":"Maintenance and Repairs","799":"Suspense","800":"Other Expenditure"}},
        "80":{"name":"General","minors":{"001":"Direction and Administration","002":"Data Collection","003":"Training","004":"Research","005":"Survey","006":"Consultancy","052":"Machinery and Equipment","190":"Assistant to Public Sector and Other","799":"Suspense","800":"Other Expenditure","901":"Deduct-Amount recovered from other"}}
    }},
    "2701":{"name":"Medium Irrigation","sub_majors":{
        "00":{"name":"General","minors":{"001":"Direction and Administration","052":"Machinery and Equipment","101":"Maintenance and Repairs","799":"Suspense","800":"Other Expenditure"}},
        "80":{"name":"General","minors":{"001":"Direction and Administration","002":"Data Collection","003":"Training","004":"Research","005":"Survey","006":"Consultancy","052":"Machinery and Equipment","190":"Assistant to Public Sector and Other","799":"Suspense","800":"Other Expenditure","901":"Deduct-Amount recovered from other"}}
    }},
    "2702":{"name":"Minor Irrigation","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Surface Water","minors":{"103":"Diversion Schemes","104":"Ayacut Development","800":"Other expenditure"}},
        "02":{"name":"Ground water","minors":{"005":"Investigation","016":"Subsidy","052":"Machinery and Equipment","800":"Other expenditure"}},
        "03":{"name":"Maintenance","minors":{"101":"Water Tanks","102":"Lift Irrigation Schemes","103":"Tube Wells"}},
        "80":{"name":"General","minors":{"001":"Direction and Administration","005":"Investigation","052":"Machinery and Equipments","190":"Assistance to Public Sector and other","191":"Assistance to Local bodies","799":"Suspense","800":"Other expenditure"}}
    }},
    "2705":{"name":"Command Area Development","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "2711":{"name":"Flood Control and Drainage","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Flood Control","minors":{"001":"Direction and Administration","050":"Land","052":"Machinery and Equipment","103":"Civil Works","799":"Suspense","800":"Other expenditure"}},
        "02":{"name":"Anti-sea Erosion Projects","minors":{"001":"Direction and Administration","050":"Land","052":"Machinery and Equipment","103":"Civil Works","799":"Suspense","800":"Other expenditure"}},
        "03":{"name":"Drainage","minors":{"001":"Direction and Administration","050":"Land","052":"Machinery and Equipment","103":"Civil Works","799":"Suspense","800":"Other expenditure"}}
    }},
    "2801":{"name":"Power","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Hydel Generation 001 Direction and Administration","minors":{"005":"Investigation","052":"Machinery and Equipment","101":"Purchase of Power","799":"Suspense","800":"Other expenditure"}},
        "02":{"name":"Thermal Power","minors":{"005":"Investigation","052":"Machinery and Equipment","101":"Purchase of Power","102":"Badarpur Thermal Power Station.","799":"Suspense","800":"Other expenditure"}},
        "03":{"name":"Nuclear Power","minors":{"001":"Direction and Administration","005":"Investigation","052":"Machinery and Equipment","101":"Fuel Inventory","103":"Waste Management","799":"Suspense","800":"Other expenditure"}},
        "04":{"name":"Diesel/Gas Power","minors":{"005":"Investigation","052":"Machinery and Equipment","799":"Suspense","800":"Other expenditure"}},
        "05":{"name":"Transmission and","minors":{"005":"Investigation","052":"Machinery and Equipment","106":"Development of Power Systems-National Load","799":"Suspense","800":"Other expenditure"}},
        "06":{"name":"Rural Electrification 001 Direction and Administration","minors":{"005":"Investigation","052":"Machinery and Equipment","101":"Purchase of Power","102":"Rajiv Gandhi Gramin Vidyut Yojna","103":"Deen Dayal Upadhyaya Gram Jyoti Yojna","799":"Suspense","800":"Other expenditure"}},
        "80":{"name":"General 001 Direction and Administration","minors":{"003":"Training","004":"Research and Development","005":"Investigation","101":"Assistance to Electricity Boards","102":"Administration of Electricity Act, 2003","103":"Administration of Energy Conservation Act,","800":"Other expenditure"}}
    }},
    "2802":{"name":"Petroleum","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Exploration and","minors":{"001":"Direction and Administration","003":"Training","004":"Research and Development","101":"Assistance for Oil and Gas Exploration","102":"Off-Shore Oil Development and Production","104":"On-shore Oil Development and Production","105":"Gas Development and Production","106":"Payment of net proceeds of Cess on Indigenous","800":"Other expenditure"}},
        "02":{"name":"Refining and Marketing of","minors":{"001":"Direction and Administration","101":"Refining of Oil","102":"Marketing of Oil","103":"Marketing of Gas","104":"Setting up of Natural Gas Pipeline","800":"Other expenditure"}},
        "80":{"name":"General","minors":{"101":"Payment to Oil Companies in settlement of","102":"Subsidy to Oil Marketing Companies","103":"Payment to Oil Marketing Companies as","106":"Assistance to Autonomous Bodies"}}
    }},
    "2803":{"name":"Coal and Lignite","sub_majors":{
        "00":{"name":"General","minors":{"001":"Direction and Administration","003":"Training","004":"Research and Development","101":"Assistance to coal and lignite companies","102":"Exploration & Detailed Drilling","800":"Other expenditure"}}
    }},
    "2810":{"name":"New and Renewable Energy","sub_majors":{
        "00":{"name":"General","minors":{"101":"Grid Interactive and Distributed Renewable","102":"Renewable Energy for Rural Applications","103":"Renewable Energy for Urban, Industrial &","104":"Research, Design & Development in","105":"Supporting Programmes.","800":"Other expenditure"}}
    }},
    "2851":{"name":"Village and Small Industries","sub_majors":{
        "00":{"name":"General","minors":{"001":"Direction and Administration","003":"Training","004":"Research and Development","101":"Industrial Estates","102":"Small Scale Industries","103":"Handloom Industries","104":"Handicraft Industries","105":"Khadi and Village Industries","106":"Coir Industries","107":"Sericulture Industries","108":"Powerloom Industries","109":"Monitoring and Evaluation","110":"Composite village and Small Industries and","111":"Employment Scheme for Unemployed","200":"Other Village Industries","800":"Other expenditure"}}
    }},
    "2852":{"name":"Industries","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Iron and Steel","minors":{"101":"Mining","105":"Manufacture"}},
        "02":{"name":"Cement and Non-metallic","minors":{"205":"Cement","600":"Others"}},
        "03":{"name":"Fertilizer Industries","minors":{"004":"Research and Development","101":"Fertilizer Subsidy","129":"Issue of Special Bonds to Fertilizers","800":"Other expenditure"}},
        "04":{"name":"Petrochemical industries","minors":{"101":"Petrochemicals (Central Sector Scheme)"}},
        "05":{"name":"Chemical and","minors":{"205":"Chemicals and Pesticides","206":"Drugs and Pharmaceuticals"}},
        "06":{"name":"Engineering Industries","minors":{"101":"Other Industrial machinery Industries","102":"Transport Equipment Industries","103":"Other Engineering Industries","203":"Electrical Engineering Industries"}},
        "07":{"name":"Telecommunication and","minors":{"101":"Telecommunications","102":"Digital India Programme","103":"Regulation and Certification","188":"Assistance to Autonomous and Other Bodies","202":"Electronics","800":"Other expenditure"}},
        "08":{"name":"Consumer Industries","minors":{"101":"Edible Oils","201":"Sugar","202":"Textiles","204":"Leather","206":"Distilleries","215":"Paper and Newsprint","600":"Others"}},
        "09":{"name":"Atomic Energy Industries","minors":{"001":"Direction and Administration","101":"Isotopes","102":"Atomic Fuels","103":"Thorium Extraction","104":"Fabrication of Equipment","106":"Waste Treatment Facilities","200":"Common Facilities","201":"Atomic Minerals Development","202":"Nuclear Fuel Complex","203":"Fuel Reprocessing","204":"Heavy Water Plant","208":"Rare Earth Development","209":"Centre for Advanced Technology","210":"Phosphatic Rare Earth Extraction (PREE)","211":"Operating Plants for Nuclear Recycle Board","800":"Other expenditure"}},
        "80":{"name":"General","minors":{"001":"Direction and Administration","003":"Industrial Education-Research and Training","101":"Standardisation and Quality Control","102":"Industrial Productivity","103":"Tariff and Price Regulation","104":"Industrial Promotion","800":"Other expenditure"}}
    }},
    "2853":{"name":"Non-ferrous Mining and Metallurgical Industries","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Geological Survey of","minors":{"003":"Training","004":"Research and Development","005":"Investigation","101":"Survey and Mapping","102":"Mineral Exploration","103":"Information Dissemination","200":"Other Explorations","800":"Other expenditure"}},
        "02":{"name":"Regulation and","minors":{"001":"Direction and Administration","003":"Training","004":"Research and Development","101":"Survey and Mapping","102":"Mineral Exploration","104":"Bureau of Mines","190":"Assistance to Public Sector and other","800":"Other expenditure"}}
    }},
    "2875":{"name":"Other Industries","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Opium and Alkaloid","minors":{"001":"Direction and Administration","107":"Ghazipur Opium Factory","108":"Neemuch Opium factory","109":"Ghazipur Alkaloid Works","110":"Neemuch Alkaloid Works"}},
        "60":{"name":"Other Industries","minors":{"190":"Assistance to Public Sector and Other","800":"Other expenditure"}}
    }},
    "2885":{"name":"Other Outlays on Industries and Minerals","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Industrial Financial","minors":{"101":"Assistance to Industrial Finance Institutions","102":"Payments to Development Bank out of the","800":"Other Expenditure"}},
        "02":{"name":"Development of Backward","minors":{"101":"Subsidies","800":"Other expenditure"}},
        "03":{"name":"Industrial Corridors Each Indusd","minors":{"800":"Other Receipts or Expenditure"}},
        "60":{"name":"Others","minors":{"800":"Other expenditure"}}
    }},
    "3001":{"name":"Indian Railways Policy Formulation Direction Research and other Organisation","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "3002":{"name":"Indian Railways Commercial Lines Working Expenses","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"General Superintendence","minors":{"108":"General Management including general","109":"Financial Management","110":"Personnel Management","111":"Materials Management","112":"Way and Works Management","113":"Rolling Stock Management","114":"Electrical Management","115":"Signal and Telecommunication Management","116":"Traffic Management"}},
        "02":{"name":"Repairs and Maintenance","minors":{"117":"Establishment in offices","118":"Maintenance of permanent way","119":"Maintenance of Bridge work and Tunnels","120":"Maintenance of Service buildings (other than","121":"Water Supply, Sanitation and Roads (Other","122":"Other repairs and maintenance","123":"Special repairs pertaining to breaches,","129":"Credits or Recoveries"}},
        "03":{"name":"Repairs and Maintenance","minors":{"117":"Establishment in offices","125":"Steam Locomotives","126":"Diesel Locomotives","127":"Electric Locomotives","128":"Rail cars, ferry steamers and other","129":"Credits or recoveries"}},
        "04":{"name":"Repairs and Maintenance","minors":{"117":"Establishment in offices","129":"Credits or recoveries","130":"Carriages","131":"Wagons","132":"Electrical Multiple Unit /Mainline Electrical","133":"Electrical General Services-Train lighting, fans","134":"Diesel Multiple Unit Coaches","200":"Miscellaneous Repairs and Maintenance"}},
        "05":{"name":"Repairs & Maintenance","minors":{"117":"Establishment in offices","129":"Credits or recoveries","138":"Plant and Equipment-Way and Works","139":"Plant and Equipment - Mechanical","140":"Plant and Equipment-Electrical","141":"Plant and Equipment-Signaling","142":"Plant and Equipment-Telecommunication","143":"Rental, lease and spectrum charges for","144":"Other Plant & Equipment-General and Traffic"}},
        "06":{"name":"Operating Expenses","minors":{"125":"Steam Locomotives","126":"Diesel Locomotives","127":"Electric Locomotives","129":"Credits or recoveries","130":"Carriages and Wagons","137":"Electrical Multiple Unit/Mainline Electrical","145":"Traction (other than rolling stock) and General","146":"Signaling and Telecommunication","147":"Ferry Services and rail cars"}},
        "07":{"name":"Operating Expenses-","minors":{"117":"Establishment in offices","129":"Credits or recoveries","148":"Station Operations","149":"Yard Operations","153":"Transshipment and repacking operations","154":"Trains Operations","155":"Safety","200":"Other Miscellaneous expenses"}},
        "08":{"name":"Operating expenses-Fuel","minors":{"129":"Credits or recoveries","156":"Steam Traction","157":"Diesel Traction","158":"Electric Traction"}},
        "09":{"name":"Staff Welfare and","minors":{"052":"Residential and Welfare Buildings - Repairs","106":"Canteen and Other staff amenities","107":"Educational facilities","108":"Medical Services","129":"Credits or recoveries","282":"Health and Welfare Services","800":"Miscellaneous Expenses"}},
        "10":{"name":"Miscellaneous-Working","minors":{"101":"Hospitality and Entertainment Expenses","102":"Catering","103":"Compensation-Claims","104":"Workmen's and other compensation claims","105":"Security","106":"Cost of Training of staff","129":"Credits or recoveries","800":"Other expenses"}},
        "11":{"name":"Provident Fund, Pension","minors":{"101":"Superannuation and retiring pension","102":"Commuted Pension","103":"Ex-gratia pension","107":"Family Pension","108":"Death-cum-retirement gratuity","109":"Other allowances, other pensions and other","110":"Gratuities, Special Contribution to Provident","111":"Leave Encashment Benefits","129":"Credits or recoveries"}},
        "12":{"name":"Appropriation to Funds","minors":{"101":"Appropriation to Depreciation Reserve Fund","102":"Appropriation to Pension Fund"}},
        "13":{"name":"Suspense","minors":{"101":"Demands payable","129":"Credits or recoveries","700":"Miscellaneous advances"}},
        "14":{"name":"Government Contribution 101 Government Contribution for Defined","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "3003":{"name":"Indian Railways Strategic Lines Working Expenses","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"General Superintendence","minors":{"108":"General management including general","109":"Financial management","110":"Personnel management","111":"Materials management","112":"Way and Works management","113":"Rolling stock management","114":"Electrical management","115":"Signal and Telecommunication management","116":"Traffic management"}},
        "02":{"name":"Repairs and Maintenance","minors":{"117":"Establishment in offices","118":"Maintenance of permanent Way and Works","119":"Maintenance of Bridge work and Tunnels","120":"Maintenance of service buildings (other than","121":"Water Supply, Sanitation and Roads (other","122":"Other repairs and Maintenance","123":"Special repairs pertaining to breaches,","129":"Credits or recoveries"}},
        "03":{"name":"Repairs and Maintenance","minors":{"117":"Establishment in offices","125":"Steam locomotives","126":"Diesel locomotives","127":"Electric Locomotives","128":"Rail cars, Ferry steamers and other","129":"Credits or recoveries"}},
        "04":{"name":"Repairs and Maintenance","minors":{"117":"Establishment in offices","129":"Credits or recoveries","130":"Carriages","131":"Wagons","132":"Electrical Multiple Unit /Mainline electrical","133":"Electrical General Services-Train lighting, fans","134":"Diesel Multiple Unit Coaches","200":"Miscellaneous repairs and maintenance"}},
        "05":{"name":"Repairs and Maintenance","minors":{"117":"Establishment in offices","129":"Credits or recoveries","138":"Plant and Equipment-Way & Works","139":"Plant and Equipment -Mechanical","140":"Plant and Equipment-Electrical","141":"Plant and Equipment -Signaling","142":"Plant and Equipment-Telecommunication","143":"Rental, lease and spectrum charges for","144":"Other Plant and Equipment-General and"}},
        "06":{"name":"Operation Expenses","minors":{"125":"Steam Locomotives","126":"Diesel Locomotives","127":"Electric Locomotives","129":"Credits or recoveries","130":"Carriages and Wagons","137":"Electrical Multiple Unit/Mainline Electrical","145":"Traction (other than Rolling stock) and","146":"Signaling and Telecommunication","147":"Ferry services and rail cars"}},
        "07":{"name":"Operating Expenses-","minors":{"117":"Establishment in offices","129":"Credits or recoveries","148":"Station Operations","149":"Yard Operations","153":"Transshipments and repacking operations","154":"Trains operations","155":"Safety","200":"Other Miscellaneous expenses"}},
        "08":{"name":"Operating Expenses-","minors":{"129":"Credits or recoveries","156":"Steam Traction","157":"Diesel Traction","158":"Electric Traction"}},
        "09":{"name":"Staff Welfare and","minors":{"052":"Residential and Welfare Buildings - Repairs","106":"Canteen and other staff amenities","107":"Educational facilities","108":"Medical Services","129":"Credits or recoveries","282":"Health and Welfare Services","800":"Miscellaneous Expenses"}},
        "10":{"name":"Miscellaneous Working","minors":{"101":"Hospitality and Entertainment Expenses","102":"Catering","103":"Compensation claims","104":"Workmen's and Other compensation claims","105":"Security","106":"Cost of Training of staff","129":"Credits or recoveries","800":"Other Expenses"}},
        "11":{"name":"Provident Fund, Pension","minors":{"101":"Superannuation and retiring pension","102":"Commuted Pension","103":"Ex-gratia pensions","107":"Family Pension","108":"Death-cum-retirement gratuity","109":"Other allowances, other pensions and other","110":"Gratuities, Special Contribution to Provident","111":"Leave Encashment Benefits","129":"Credits or recoveries"}},
        "12":{"name":"Appropriation to Funds","minors":{"101":"Appropriation to Depreciation Reserve Fund","102":"Appropriation to Pension Fund"}},
        "13":{"name":"Suspense","minors":{"101":"Demands payable","129":"Credits or Recoveries","700":"Miscellaneous Advances"}},
        "14":{"name":"Government Contribution 101 Government Contribution for Defined","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "3004":{"name":"Indian Railways Open Line Works Revenue","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Commercial Lines-","minors":{"101":"Amount Transferred from Major Head ‘5002’"}},
        "02":{"name":"Strategic Lines-Revenue","minors":{"101":"Amount Transferred from Major Head ‘5003’"}}
    }},
    "3005":{"name":"Payments to General Revenues","sub_majors":{
        "00":{"name":"General","minors":{"101":"Dividend to General Revenues","102":"Contributions to General Revenues for Grants","103":"Contributions to General Revenues for"}}
    }},
    "3006":{"name":"Appropriation from Railway Surplus","sub_majors":{
        "00":{"name":"General","minors":{"102":"Appropriation to Railway Development Fund","103":"Appropriation to Railway Capital Fund.","105":"Appropriation to Railway Safety Fund.","107":"Appropriation to Loan Repayment Reserve"}}
    }},
    "3007":{"name":"Repayment of Loans taken from General Revenues","sub_majors":{
        "00":{"name":"General","minors":{"101":"Repayment of Loans - Development Fund-","102":"Repayment of Loans - Development Fund-","103":"Interest on Loans to Development Fund-","104":"Interest on Loans - Development Fund-","107":"Payment of deferred Dividend liability","901":"Deduct-Amount met from Railway","902":"Deduct-Amount met from Railway"}}
    }},
    "3051":{"name":"Ports and Light Houses","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Major Ports","minors":{"001":"Direction and Administration","005":"Investigation","101":"Construction and Repairs","102":"Port Management","103":"Dredging and Surveying","104":"Piloting","105":"Dockyard and Dry docking","106":"Stevedoring","107":"Ferry Services","108":"Assistance to Port Trusts","800":"Other expenditure"}},
        "02":{"name":"Minor Ports","minors":{"001":"Direction and Administration","005":"Investigation","101":"Construction and Repairs","102":"Port Management","103":"Dredging and Surveying","104":"Piloting","105":"Dockyard and Dry docking","106":"Stevedoring","107":"Ferry Services","800":"Other expenditure"}},
        "03":{"name":"Light Houses and Light","minors":{"001":"Direction and Administration","101":"Light Houses - Working Expenses","102":"Light Ships - Working Expenses","800":"Other expenditure"}},
        "80":{"name":"General","minors":{"001":"Direction and Administration","003":"Training","004":"Research and Development","190":"Assistance to Public Sector and Other","800":"Other expenditure"}}
    }},
    "3052":{"name":"Shipping","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Overseas Shipping","minors":{"001":"Direction and Administration","003":"Training and Education","101":"Regulation and Inspection","102":"Seamen’s' Welfare","103":"Shipping Services","190":"Assistance to Public Sector and Other","800":"Other expenditure"}},
        "02":{"name":"Coastal Shipping","minors":{"001":"Direction and Administration","003":"Training Education","101":"Regulation and Inspection","102":"Seamen’s' Welfare","103":"Shipping Services","800":"Other expenditure"}},
        "80":{"name":"General","minors":{"001":"Direction and Administration","003":"Training","004":"Research and Development","800":"Other expenditure"}}
    }},
    "3053":{"name":"Civil Aviation","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Air Services","minors":{"190":"Assistance to Public Sector and Other","101":"Schemes for NE Region","800":"Other expenditure"}},
        "02":{"name":"Airports","minors":{"102":"Aerodromes","190":"Assistance to Public Sector and Other","800":"Other expenditure"}},
        "60":{"name":"Other Aeronautical","minors":{"101":"Communications","102":"Navigation and Air Route Services","103":"Safety","104":"Traffic Control","800":"Other expenditure"}},
        "80":{"name":"General","minors":{"001":"Direction and Administration","003":"Training and Education","004":"Research and Development","101":"Inspection","102":"Civil Aviation Security","283":"Housing","800":"Other expenditure"}}
    }},
    "3054":{"name":"Roads and Bridges","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"National Highways","minors":{"052":"Machinery and Equipment","101":"National Highways Permanent Bridges","104":"National Highways Urban Links","337":"Road works","799":"Suspense","800":"Other expenditure"}},
        "02":{"name":"Strategic and Border","minors":{"052":"Machinery and Equipment","102":"Bridges","337":"Road works","799":"Suspense","800":"Other expenditure"}},
        "03":{"name":"State Highways","minors":{"052":"Machinery and Equipment","102":"Bridges","103":"Maintenance and Repairs","337":"Road works","799":"Suspense","800":"Other expenditure"}},
        "04":{"name":"District and Other","minors":{"105":"Maintenance and Repairs","337":"Road works","338":"Pradhan Mantri Gram Sadak Yojana","800":"Other expenditure"}},
        "05":{"name":"Roads of Inter State or","minors":{"052":"Machinery and Equipment","102":"Bridges","337":"Road works","799":"Suspense","800":"Other expenditure"}},
        "80":{"name":"General","minors":{"001":"Direction and Administration","004":"Research and Development","052":"Machinery and Equipment","107":"Railway Safety Works","190":"Assistance to Public Sector and Other","797":"Transfers to/from Reserve Fund/Deposit","799":"Suspense","800":"Other expenditure"}}
    }},
    "3055":{"name":"Road Transport","sub_majors":{
        "00":{"name":"General","minors":{"001":"Direction and Administration","003":"Training","004":"Research","101":"Solatium Fund Authority","190":"Assistance to Public Sector and Other","800":"Other expenditure"}}
    }},
    "3056":{"name":"Inland Water Transport","sub_majors":{
        "00":{"name":"General","minors":{"001":"Direction and Administration","003":"Training and Research","101":"Hydrographic Survey","104":"Navigation","105":"Landing Facilities","190":"Assistance to Public Sector and Other","800":"Other expenditure"}}
    }},
    "3075":{"name":"Other Transport Services","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"River Training Works","minors":{"201":"Farakka Project","600":"Other River Training Works"}},
        "60":{"name":"Others","minors":{"001":"Direction and Administration","003":"Training","004":"Research","101":"Subsidy to Railways towards Dividend Relief","102":"Reimbursement of losses on operating","800":"Other expenditure"}}
    }},
    "3201":{"name":"Postal Services","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"General Administration","minors":{"001":"Direction and Administration","101":"Control and Supervision"}},
        "02":{"name":"Operation","minors":{"003":"Training","101":"Postal Net Work","102":"Mail sorting","103":"Conveyance of Mails","104":"Mechanisation and Modernisation"}},
        "03":{"name":"Agency Services","minors":{"101":"Banking and Life Insurance","200":"Other Services"}},
        "04":{"name":"Accounts and Audit","minors":{"101":"Audit","102":"Accounts"}},
        "05":{"name":"Engineering","minors":{"053":"Maintenance","101":"Petty Works"}},
        "06":{"name":"Amenities to Staff","minors":{"101":"Amenities to Staff"}},
        "07":{"name":"Pension","minors":{"101":"Superannuation and retirement allowances","102":"Commuted value of Pension","103":"Compassionate allowances","104":"Gratuities","106":"Contribution to Employees' Provident Fund","107":"Family Pension","108":"Leave Encashment Benefits","109":"Ex-gratia payments arising out of Special","110":"Government Contribution for Defined","200":"Other Pensions"}},
        "08":{"name":"Stationery and Printing","minors":{"101":"Postcards, envelops, stamps etc.","102":"Stationery and forms printing, storage and"}},
        "60":{"name":"Other Expenses","minors":{"009":"Depreciation","101":"Contribution towards Capital Expenditure","102":"Social Security and Welfare Programmes","800":"Other expenditure"}}
    }},
    "3225":{"name":"Telecommunication Services","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"General Administration","minors":{"001":"Direction and Administration","101":"Control and Supervision","799":"Suspense"}},
        "02":{"name":"Operation","minors":{"003":"Operational Training","101":"Telephone Exchanges","102":"Telephone Revenue Accounts","103":"Telegraphs","104":"Radio","799":"Suspense"}},
        "03":{"name":"Stores and Factories","minors":{"101":"Stores Depots","102":"Stores Accounting","103":"Factories","799":"Suspense","800":"Miscellaneous expenditure"}},
        "04":{"name":"Research and","minors":{"004":"Telecommunication Engineering Centre","799":"Suspense"}},
        "05":{"name":"Engineering","minors":{"003":"Training (Engineering)","051":"Construction (Civil Works)","053":"Maintenance","101":"Petty Works","102":"Construction (Engineering Works)","203":"Technical and Development Circle","799":"Suspense"}},
        "06":{"name":"Accounts and Audit","minors":{"101":"Audit","102":"Accounts","799":"Suspense"}},
        "07":{"name":"Amenities to Staff","minors":{"101":"Amenities to Staff","799":"Suspense"}},
        "08":{"name":"Pension","minors":{"101":"Superannuation and retirement allowances","102":"Commuted value of Pension","103":"Compassionate allowances","104":"Gratuities","106":"Contribution to Employees' Provident Fund","107":"Family Pensions","108":"Leave Encashment Benefits","200":"Other Pensions"}},
        "09":{"name":"Stationery and Printing","minors":{"101":"Stationery and Printing"}},
        "10":{"name":"Telecommunication","minors":{"001":"Direction and Administration","003":"Training","004":"Research & Development","103":"Compensation to Service Providers for","190":"Investments in Public Sector and other","796":"Tribal Area Sub-plan","797":"Transfer to Reserve Fund","798":"International Co-operation","800":"Other Expenditure","902":"Deduct-Amount met from USO Fund","911":"Deduct-Recoveries of over payments"}},
        "60":{"name":"Other Expenses","minors":{"009":"Depreciation","101":"Contribution towards capital Expenses","102":"Social Security and Welfare Programmes","190":"Assistance to Public Sector and Other","800":"Other expenditure"}}
    }},
    "3230":{"name":"Dividends to General Revenues","sub_majors":{
        "00":{"name":"General","minors":{"101":"Dividends to General Revenues","902":"Deduct - Amount met from"}}
    }},
    "3231":{"name":"Appropriations from Telecommunications Surplus","sub_majors":{
        "00":{"name":"General","minors":{"701":"Appropriations to Telecommunications Capital","702":"Appropriations to Telecommunications"}}
    }},
    "3232":{"name":"Repayment of Loans taken from General Revenues by Telecommunications","sub_majors":{
        "00":{"name":"General","minors":{"101":"Repayment of Principal","102":"Interest"}}
    }},
    "3252":{"name":"Satellite Systems","sub_majors":{
        "00":{"name":"General","minors":{"001":"Direction and Administration","003":"Training","004":"Research and Development","053":"Operation and Maintenance","101":"Management","800":"Other expenditure"}}
    }},
    "3275":{"name":"Other Communication Services","sub_majors":{
        "00":{"name":"General","minors":{"101":"Wireless Planning and Coordination","102":"Monitoring Services","103":"Compensation to Service provider for","800":"Other expenditure"}}
    }},
    "3401":{"name":"Atomic Energy Research","sub_majors":{
        "00":{"name":"General","minors":{"004":"Research and Development","101":"Control and Regulatory functions","102":"Surveys and Prospecting for Atomic Minerals","104":"Health Schemes","200":"Common Facilities","283":"Housing","798":"International Co-operation","800":"Other expenditure"}}
    }},
    "3402":{"name":"Space Research","sub_majors":{
        "00":{"name":"General","minors":{"001":"Direction and Administration","101":"Space Technology","102":"Space Applications","103":"Space Sciences","104":"Health Schemes","105":"Indian National Satellite Systems (INSAT)","200":"Common Services","283":"Housing","800":"Other expenditure"}}
    }},
    "3403":{"name":"Earth System Science","sub_majors":{
        "00":{"name":"General","minors":{"003":"Training","004":"Research and Development","101":"Oceanographic Survey","102":"Antarctic Research","103":"Assistance for Oceanographic Research","104":"Polymetallic Nodules Programme","105":"Research and Operations","200":"Other Research Schemes","800":"Other expenditure"}}
    }},
    "3425":{"name":"Other Scientific Research","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Survey of India","minors":{"001":"Direction and Administration","003":"Training","101":"Topographical Survey","102":"Assistance to Scientific bodies","103":"Publications of map, charts, reports etc.","104":"Surveys of Developmental Projects","283":"Housing","800":"Other expenditure"}},
        "02":{"name":"Pharmaceutical Research","minors":{"101":"Assistance for Pharmaceutical Research"}},
        "60":{"name":"Others","minors":{"001":"Direction and Administration","004":"Research and Development","101":"National Test Houses","102":"National Atlas and Thematic Mapping","151":"Assistance to Council of Scientific and","200":"Assistance to other Scientific bodies","600":"Other Schemes","800":"Other expenditure"}}
    }},
    "3435":{"name":"Ecology and Environment","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Survey (Botanical)","minors":{"001":"Direction and Administration","004":"Research","005":"Investigation","800":"Other expenditure"}},
        "02":{"name":"Survey (Zoological)","minors":{"001":"Direction and Administration","003":"Training","004":"Research","005":"Investigation","800":"Other expenditure"}},
        "03":{"name":"Environmental Research","minors":{"003":"Environmental Education/ Training/Extension","101":"Conservation Programmes","102":"Environmental Planning and Coordination","103":"Research and Ecological Regeneration","104":"Climate Change Action Programme","798":"International Co-operation"}},
        "04":{"name":"Prevention and Control of","minors":{"101":"Prevention of pollution of National Rivers","103":"Prevention of air and water pollution","104":"Impact Assessment","800":"Other expenditure"}},
        "60":{"name":"Others","minors":{"800":"Other expenditure"}}
    }},
    "3451":{"name":"Secretariat Economic Services","sub_majors":{
        "00":{"name":"General","minors":{"090":"Secretariat","091":"Attached Offices","092":"Other Offices","101":"Niti Aayog","102":"District Planning Machinery"}}
    }},
    "3452":{"name":"Tourism","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Tourist Infrastructure","minors":{"101":"Tourist Centre","102":"Tourist Accommodation","103":"Tourist Transport service","190":"Assistance to Public Sector and Other","800":"Other expenditure"}},
        "80":{"name":"General","minors":{"001":"Direction and Administration","003":"Training","104":"Promotion and Publicity","798":"International Co-operation","800":"Other expenditure"}}
    }},
    "3453":{"name":"Foreign Trade and Export Promotion","sub_majors":{
        "00":{"name":"General","minors":{"101":"Foreign Trade Control","102":"Trade Representation","103":"Trade Information and Statistics","104":"Trade demonstration and publicity","105":"Quality Control of Exports","106":"Administration of Export Promotion","107":"Export Subsidy","108":"Trade Remedies and Trade Defence","190":"Assistance for Public Sector and other","194":"Assistance for export promotion and market","798":"International Co-operation","800":"Other expenditure"}}
    }},
    "3454":{"name":"Census Surveys and Statistics","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Census","minors":{"001":"Direction and Administration","101":"Computerisation of census Data","800":"Other expenditure"}},
        "02":{"name":"Surveys and Statistics","minors":{"110":"Gazetter and Statistical Memoirs","111":"Vital Statistics","112":"Economic Advice and Statistics","201":"National Sample Survey","202":"Indian Statistical Institute","203":"Data Informatics and Innovation Division","204":"Central Statistics","205":"Stale Statistical Agency","206":"Unique Identification Scheme.","800":"Other expenditure"}}
    }},
    "3455":{"name":"Meteorology","sub_majors":{
        "00":{"name":"General","minors":{"001":"Direction and Administration","003":"Training","004":"Research and Development","101":"Satellite Services (will include space and","102":"Observatories and Weather Stations","104":"Instrumentation","200":"Other Meteorological Services","798":"International Co-operation","800":"Other expenditure"}}
    }},
    "3456":{"name":"Civil Supplies","sub_majors":{
        "00":{"name":"General","minors":{"001":"Direction and Administration","101":"Inspection","102":"Civil Supplies Scheme","103":"Consumer Subsidies","104":"Consumer Welfare Fund","190":"Assistance to Public Sector and Other","195":"Assistance to Consumers' Cooperatives in","196":"Assistance to Consumers' Cooperatives in","800":"Other expenditure"}}
    }},
    "3465":{"name":"General Financial and Trading Institutions","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"General Financial","minors":{"190":"Assistance to General Financial Institutions","800":"Other expenditure"}},
        "02":{"name":"Trading Institutions","minors":{"101":"Trading operation in Liquors etc.","192":"Assistance to Trading Institutions","800":"Other expenditure"}}
    }},
    "3466":{"name":"International Financial Institutions","sub_majors":{
        "00":{"name":"General","minors":{"101":"International Development Association","102":"Asian Development Bank","103":"International Finance Corporation","104":"African Development Fund/Bank","800":"Other expenditure"}}
    }},
    "3475":{"name":"Other General Economic Services","sub_majors":{
        "00":{"name":"General","minors":{"101":"Regulation of Monopolies and Restrictive","102":"Regulation of Patents, Designs and Trade","103":"Quality Control and Standardisations","105":"Regulation of Joint Stock Companies","106":"Regulation of Weights and Measures","107":"Regulation of Markets","108":"Urban Oriented Employment Programmes","109":"Nehru Rozgar Yojana.","110":"Exchange loss under Foreign Currency (Non-","111":"Exchange Loss under Resurgent India Bonds","112":"Exchange Loss under India Millennium","113":"Fees to Portfolio Managers for management of","114":"Debt Relief Schemes","115":"Financial Support for Infrastructure","116":"Commission for Sovereign Gold Bond","117":"Commission for Gold Monetisation Scheme,","200":"Regulation of Other Business Undertakings","201":"Land Ceilings (other than agricultural land)","798":"International Co-operation","800":"Other expenditure"}}
    }},
    "3601":{"name":"Grants-in-aid to State Governments","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Non-Plan Grants","minors":{"101":"Grants under the Constitution (Distribution of","102":"Grants in lieu of Tax on Railway Passenger","103":"Grants on account of Agricultural Wealth Tax","104":"Grants under the Proviso to Article 275(1) of","105":"Grants from Central Road Fund","107":"Compensation to meet revenue loss on","108":"Grants in lieu of pension contributions","109":"Grants towards contribution to State Disaster","110":"Grants to cover gap in resources.","111":"States' share in the proceeds of the Voluntary"}},
        "02":{"name":"Grants for State Plan","minors":{"101":"Block Grants","102":"Grants as advance Plan Assistance for relief on","103":"Grants against External Assistance received in","104":"Grants under Proviso to Article 275(1) of the","105":"Grants from Central Road Fund"}},
        "03":{"name":"Grants for Central Plan","minors":{"101":"Special Central additive to S.C. component","102":"Special Central additive to Tribal sub-plan","103":"National Rural Employment Programme","104":"Grants under Proviso to Article 275(1) of the","106":"Minor Ports-Development of Minor Ports"}},
        "04":{"name":"Grants for Centrally","minors":{"104":"Grants under Proviso to Article 275 (1) of the","105":"Grants from Central Road Fund"}},
        "05":{"name":"Grants for Special Plan","minors":{"101":"Schemes of North Eastern Council","102":"Development of Border Areas.","104":"Special Package for Bodoland Territorial","105":"Special Package for economic development of","106":"Special Package for Dima Hasao Autonomous"}},
        "06":{"name":"Centrally Sponsored Schemes","minors":{"101":"Central Assistance/Share-I","102":"Externally Aided Projects-Grants for Centrally","103":"Grants under proviso to Article 275(1) of the","104":"Grants from Central Road and Infrastructure","105":"Other General Services-Urban Oriented","106":"Central Assistance/Share-II"}},
        "07":{"name":"Finance Commission Grants","minors":{"101":"Post Devolution revenue Deficit Grant","102":"Grants for Rural Local Bodies","103":"Grants for Urban Local Bodies","104":"Grants in aid for State Disaster Response Fund","105":"General (relief on Account of Natural","106":"Grants for Health Sector","107":"Grants for Incubation of New Cities","108":"Grants for Shared Municipal Services"}},
        "08":{"name":"Other Transfer/Grants to States","minors":{"101":"Grants to Autonomous Councils and areas","102":"Central Pool of Resources for North East","103":"Schemes of North Eastern Council","104":"Grants under proviso to Article 275(1) of the","105":"Grants as advance Assistance for relief on","106":"Grants towards Contribution to National","107":"Grants in lieu of Tax on Railway Passenger","108":"Grants from Central Road and Infrastructure","109":"Grants in lieu of pension contribution","110":"Grants to cover gap in resources","111":"Special Assistance","112":"Compensation for loss of revenue arising out"}}
    }},
    "3602":{"name":"Grants-in-aid to Union Territory Governments with Legislature","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Non-Plan Grants","minors":{"101":"Grants to meet Non-Plan deficit","102":"Grants in lieu of share in Central Taxes","105":"Grants from Central Road Fund","107":"Compensation to meet revenue loss on"}},
        "02":{"name":"Grants for Union","minors":{"101":"Block Grants","102":"Grants as advance Plan Assistance for relief","103":"Grants against External Assistance received","105":"Grants from Central Road Fund"}},
        "03":{"name":"Grants for Central Plan","minors":{"103":"National Rural Employment Programme"}},
        "04":{"name":"Grants for Centrally","minors":{"105":"Grants from Central Road Fund"}},
        "05":{"name":"Grants for Special Plan","minors":{"101":"Schemes of North Eastern Council"}},
        "06":{"name":"Centrally Sponsored Schemes","minors":{"101":"Central Assistance/Share-I","102":"Externally Aided Projects-Grants for Centrally","103":"Waste Land Development-National Waste","106":"Central Assistance/Share-II"}},
        "07":{"name":"Finance Commission Grants","minors":{"101":"General (relief on Account of Natural"}},
        "08":{"name":"Other Transfer/Grants to Union","minors":{"101":"Schemes of North Eastern Council","102":"Grants to meet Revenue Deficit","103":"Grants as advance Assistance for relief on"}}
    }},
    "3604":{"name":"Compensation and Assignments to Local Bodies and Panchayati Raj Institutions","sub_majors":{
        "00":{"name":"General","minors":{"101":"Land Revenue","102":"Stamp Duty","103":"Entertainment Tax","104":"Betting Tax","105":"Terminal Tax","106":"Taxes on Vehicles","107":"Tax on Entry of Goods into local areas","108":"Taxes on Professions, Trade, Callings and","200":"Other Miscellaneous Compensations and","901":"Deduct-Recoveries of Excess payment of"}}
    }},
    "3605":{"name":"Technical and Economic Co-operation with other countries","sub_majors":{
        "00":{"name":"General","minors":{"101":"Cooperation with other countries","102":"Contribution to United Nations Development","103":"Contribution to Global Environment Trust"}}
    }},
    "3606":{"name":"Aid Materials and Equipments","sub_majors":{
        "00":{"name":"General","minors":{"201":"Assistance from Abu Dhabi fund for Arab","202":"Assistance from the Federal Austrian","203":"Assistance from the Government of the","204":"Assistance from the Government of Canada","205":"Assistance from the Government of","206":"Assistance from the Government of Denmark","207":"Assistance from the European Economic","208":"Assistance from the Government of France","209":"Assistance from the Government of Federal","210":"Assistance from the Government of Hungarian","211":"Assistance from the Government of Iraq","212":"Assistance from the Government of Italy","213":"Assistance from the International Development","214":"Assistance from I.F.A.D.","215":"Assistance from International Monetary Fund","216":"Assistance from the International Bank for","217":"Assistance from the Government of Japan","218":"Assistance from Kuwait fund for Arab","219":"Assistance from the Government of Norway","220":"Assistance from the Government of","221":"Assistance from the O.P.E.C. Special Fund","222":"Assistance from the Government of Polish","223":"Assistance from the Government of Swiss","224":"Assistance from Saudi fund for Development","225":"Assistance from the Government of United","226":"Assistance from the Agency for International","227":"Assistance from the Government of U.SA.","228":"Other miscellaneous Loans from the","229":"Assistance from the Exim Bank of U.S.A.","230":"Assistance from the Government of Russian","231":"Assistance from the Government of United","232":"Assistance from the Central Republic of","233":"Assistance from the Government of Sweden","234":"Swedish International Development Agency","235":"Assistance from UN","236":"Assistance from UNDP","237":"Assistance from UNICEF","238":"Assistance from WHO","239":"Assistance from IAEA, Vienna","240":"Assistance from DANIDA","241":"Assistance from New Zealand","242":"Assistance from the Government of Australia","243":"Assistance under Colombo Plan","244":"Assistance from I.L.O.","245":"Assistance from UNFPA","246":"Assistance from International Rice Research","247":"Assistance from Integrated Rural Development","248":"Assistance from International Development","249":"Assistance from Department for International","250":"Assistance from Global Drug Facility (GDF)","251":"Assistance from Global Fund to fight AIDS,"}}
    }},
    "4000":{"name":"Miscellaneous Capital Receipts","sub_majors":{
        "00":{"name":"General","minors":{"101":"Grants From U.S.A under the agreement on"}},
        "01":{"name":"Civil","minors":{"102":"Value of Bonus Shares","103":"Sale proceeds of American and Lease Lend","105":"Retirement of Capital/Disinvestments of","106":"Proceeds of Monetization of National","107":"Monetisation of Land","800":"Other Receipts"}},
        "02":{"name":"Telecommunications","minors":{"101":"O.Y.T Deposits","102":"Leased Telecommunication Services Deposits","103":"General and Special Category Telephone","104":"Tatkal-Telephone Scheme Deposits.","901":"Deduct-amount Transferred to major head"}},
        "03":{"name":"Disinvestment of","minors":{"190":"Disinvestment of Public Sector and other"}},
        "04":{"name":"Premium received on","minors":{"190":"Disinvestment of Public Sector and other"}},
        "05":{"name":"Enemy Properties","minors":{"101":"Sale of Financial Assets","102":"Sale of Non-Financial Assets"}},
        "06":{"name":"Defence","minors":{"101":"Monetisation of Defence Land"}}
    }},
    "4016":{"name":"Capital Outlay on Audit","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Civil Audit Offices","minors":{"800":"Other Receipts or Expenditure"}},
        "02":{"name":"Civil Accounts Offices","minors":{"800":"Other Receipts or Expenditure"}},
        "03":{"name":"Training Institutes","minors":{"800":"Other Receipts or Expenditure"}},
        "04":{"name":"Post &Telecommunications Audit Offices","minors":{"800":"Other Receipts or Expenditure"}},
        "05":{"name":"Railway Audit Offices","minors":{"800":"Other Receipts or Expenditure"}},
        "06":{"name":"Defence Audit Offices","minors":{"800":"Other Receipts or Expenditure"}},
        "07":{"name":"Commercial Audit Offices","minors":{"800":"Other Receipts or Expenditure"}},
        "08":{"name":"Overseas Audit Offices","minors":{"800":"Other Receipts or Expenditure"}},
        "09":{"name":"Centralised Procurement","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "4046":{"name":"Capital Outlay on Currency Coinage and Mint","sub_majors":{
        "00":{"name":"General","minors":{"101":"Currency Note Press","102":"Bank Note Press","103":"Security paper Mill","107":"Mint","108":"Silver Refinery","201":"Purchase of Metal","202":"Metal Value of uncurrent and confiscated coins","203":"Purchase of Gold and Silver","204":"Purchase of Reserve Bank Shares","205":"Import of coins from abroad","206":"Purchase of Gold","207":"Purchase of Silver","208":"Purchase of Coins from Security Printing &","800":"Other expenditure","901":"Deduct-Receipts and Recoveries on Capital"}}
    }},
    "4047":{"name":"Capital Outlay on other Fiscal Services","sub_majors":{
        "00":{"name":"General","minors":{"005":"Central Goods and Services Tax","006":"State Goods and Services Tax","007":"Union Territory Goods and Services Tax","037":"Customs","038":"Union Excise","039":"State Excise","105":"India Security Press, Nasik","107":"Security Printing Press, Hyderabad","111":"Goods and Service Tax Appellate Tribunal","800":"Other expenditure"}}
    }},
    "4055":{"name":"Capital Outlay on Police","sub_majors":{
        "00":{"name":"General","minors":{"201":"Central Reserve Police","202":"Assam Rifles","203":"Border Security Force","204":"National Security Guard","205":"Industrial Security Force","206":"Special Protection Group","207":"State Police (1)","208":"Special Police","209":"Railway Police","210":"Research, Education and Training","211":"Police Housing","212":"Delhi Police","213":"Sashastra Seema Bal","214":"Border Management","215":"Coastal Security","216":"Other Police Organisations","217":"Jammu & Kashmir Police","218":"Modernisation of Police Force","800":"Other Expenditure (5)."}}
    }},
    "4058":{"name":"Capital Outlay on Stationery and Printing","sub_majors":{
        "00":{"name":"General","minors":{"103":"Government Presses","800":"Other expenditure"}}
    }},
    "4059":{"name":"Capital Outlay on Public Works","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Office Buildings","minors":{"001":"Direction and Administration","051":"Construction (1)","052":"Machinery and Equipment","201":"Acquisition of Land","202":"Acquisition of Ready Built Accommodation","799":"Suspense","800":"Other expenditure"}},
        "60":{"name":"Other Buildings","minors":{"051":"Construction (1)","800":"Other Expenditure"}},
        "80":{"name":"General","minors":{"001":"Direction and Administration","051":"Construction (1)","052":"Machinery and Equipment","201":"Acquisition of Land","799":"Suspense","800":"Other expenditure"}}
    }},
    "4070":{"name":"Capital Outlay on other Administrative Services","sub_majors":{
        "00":{"name":"General","minors":{"003":"Training","101":"Election","105":"Commissions, Committees and Tribunals","800":"Other expenditure"}}
    }},
    "4075":{"name":"Capital Outlay on Miscellaneous General Services","sub_majors":{
        "00":{"name":"General","minors":{"112":"Payment to the Government of United","113":"Equated payments of sterling pensions","201":"Payment to Pakistan for Unique Institutions","202":"Bombay Land Scheme","203":"Properties acquired under Chapter XX-A of","204":"Acquisition of immovable property under"}},
        "10":{"name":"equal installments the balance of the principal portion of the debt in respect of","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "4076":{"name":"Capital Outlay on Defence Services","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Army","minors":{"800":"Other Receipts or Expenditure"}},
        "02":{"name":"Navy","minors":{"800":"Other Receipts or Expenditure"}},
        "03":{"name":"Air Force","minors":{"800":"Other Receipts or Expenditure"}},
        "04":{"name":"Coordination & Services","minors":{"800":"Other Receipts or Expenditure"}},
        "05":{"name":"Research & Development","minors":{"800":"Other Receipts or Expenditure"}},
        "06":{"name":"Inspection Organisation","minors":{"800":"Other Receipts or Expenditure"}},
        "07":{"name":"Special metals and Super","minors":{"800":"Other Receipts or Expenditure"}},
        "08":{"name":"Technology Development","minors":{"209":"Assistance for Prototype Development under","210":"Assistance to Small & Medium Enterprises for"}},
        "09":{"name":"Defence Services","minors":{"050":"Land","101":"Aircraft and Aero Engines","102":"Heavy and Medium Vehicles","103":"Other Equipments","104":"Joint Staff","105":"Military Farms","106":"Procurement of Rolling Stock","107":"Ex-Servicemen Contributory Health Schemes","112":"Rashtriya Rifles","113":"National Cadet Corps.","195":"Investments in Cooperatives","202":"Construction Works","204":"Naval Fleet","205":"Naval Dockyards/Projects","206":"Special Projects","799":"Stock Suspense","800":"Other Expenditure"}}
    }},
    "4202":{"name":"Capital Outlay on Education Sports Art and Culture","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"General Education","minors":{"201":"Elementary Education","202":"Secondary Education","203":"University and Higher Education","204":"Adult Education","205":"Languages Development","600":"General","800":"Other expenditure"}},
        "02":{"name":"Technical Education","minors":{"103":"Technical Schools","104":"Polytechnics","105":"Engineering Technical Colleges and","800":"Other expenditure"}},
        "03":{"name":"Sports and Youth Services","minors":{"101":"Youth Hostels","102":"Sports Stadia","800":"Other expenditure"}},
        "04":{"name":"Art and Culture","minors":{"101":"Fine Arts Education","104":"Archives","105":"Public Libraries","106":"Museums","107":"Archaeological Survey of India","108":"Anthropological Survey","109":"Acquisition of Nizam's Jewellary","800":"Other expenditure"}}
    }},
    "4210":{"name":"Capital Outlay on Medical and Public Health","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Urban Health Services","minors":{"102":"Employees State Insurance Scheme","103":"Central Govt. Health Scheme","104":"Medical Stores Depot (l)","108":"Departmental Drug Manufacture","109":"School Health Scheme","110":"Hospital and Dispensaries","200":"Other Health Schemes","800":"Other expenditure"}},
        "02":{"name":"Rural Health Services","minors":{"101":"Health Sub-Centres","102":"Subsidiary Health Centres","103":"Primary Health Centres","104":"Community Health Centres","110":"Hospitals and Dispensaries","800":"Other expenditure"}},
        "03":{"name":"Medical Education","minors":{"101":"Ayurveda","102":"Homeopathy","103":"Unani","104":"Siddha","105":"Allopathy","200":"Other Systems"}},
        "04":{"name":"Public Health","minors":{"101":"Prevention and Control of Diseases","106":"Manufacture of Sera/Vaccine","107":"Public Health Laboratories","112":"Public Health Education","200":"Other Programmes"}},
        "80":{"name":"General","minors":{"190":"Investments in Public Sector and other","800":"Other expenditure"}}
    }},
    "4211":{"name":"Capital Outlay on Family Welfare","sub_majors":{
        "00":{"name":"General","minors":{"101":"Rural Family Welfare Service","102":"Urban Family Welfare Services","103":"Maternity and Child Health","106":"Services and supplies","108":"Selected Area Programmes","190":"Investments in Public sector and other","800":"Other expenditure"}}
    }},
    "4215":{"name":"Capital Outlay on Water Supply and Sanitation","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Government Residential","minors":{"101":"Urban Water Supply","102":"Rural Water Supply","190":"Investments in Public Sector and other","800":"Other expenditure"}},
        "02":{"name":"Urban Housing","minors":{"101":"Urban Sanitation Services","102":"Rural Sanitation Services","106":"Sewerage Services","190":"Investment in Public Sector and other","800":"Other expenditure"}},
        "03":{"name":"Rural Housing","minors":{"800":"Other Receipts or Expenditure"}},
        "80":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "4216":{"name":"Capital Outlay on Housing","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "4217":{"name":"Capital Outlay on Urban Development","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"State Capital","minors":{"001":"Direction and Administration","050":"Land","051":"Construction","052":"Machinery and Equipment","190":"Investments in Public Sector and other","799":"Suspense","800":"Other expenditure"}},
        "02":{"name":"National Capital Region","minors":{"001":"Direction and Administration","050":"Land","051":"Construction","052":"Machinery and Equipment","190":"Investments in Public Sector and other","799":"Suspense","800":"Other expenditure"}},
        "03":{"name":"Integrated Development","minors":{"001":"Direction and Administration","050":"Land","051":"Construction","052":"Machinery and Equipment","190":"Investments in Public sector and other","799":"Suspense","800":"Other expenditure"}},
        "04":{"name":"Slum Area Improvement","minors":{"001":"Direction and Administration","050":"Land","051":"Construction","052":"Machinery and Equipment","190":"Investments in Public Sector and other","799":"Suspense","800":"Other expenditure"}},
        "60":{"name":"Other Urban","minors":{"001":"Direction and Administration","050":"Land","051":"Construction","052":"Machinery and Equipment","190":"Investments in Public Sector and other"}}
    }},
    "4220":{"name":"Capital Outlay on Information and Publicity","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Films","minors":{"052":"Machinery and Equipment","190":"Investments in Public Sector and other","200":"Other Buildings","201":"Studios","800":"Other expenditure"}},
        "60":{"name":"Others","minors":{"052":"Machinery and Equipment","101":"Buildings","113":"Monitoring Services","190":"Investments in Public sector and other","800":"Other expenditure"}}
    }},
    "4221":{"name":"Capital Outlay on Broadcasting","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Sound Broadcasting","minors":{"052":"Machinery and Equipment","201":"Studios","202":"Transmitters","799":"Suspense","800":"Other expenditure"}},
        "02":{"name":"Television","minors":{"052":"Machinery and Equipment","201":"Studios","202":"Transmitters","799":"Suspense","800":"Other expenditure"}},
        "80":{"name":"General","minors":{"001":"Direction and Administration","003":"Training","004":"Research and Development","101":"Satellite Systems","800":"Other expenditure"}}
    }},
    "4225":{"name":"Capital Outlay on Welfare of Scheduled Castes Scheduled Tribes Other Backward Classes and Minorities","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Welfare of Scheduled","minors":{"102":"Economic Development","190":"Investments in Public Sector and other","277":"Education","282":"Health","283":"Housing","800":"Other expenditure"}},
        "02":{"name":"Welfare of Scheduled","minors":{"102":"Economic Development","190":"Investments in Public Sector and other","277":"Education","282":"Health","283":"Housing","800":"Other expenditure"}},
        "03":{"name":"Welfare of Backward","minors":{"102":"Economic Development","190":"Investments in Public Sector and other","277":"Education","282":"Health","283":"Housing","800":"Other expenditure"}},
        "04":{"name":"Welfare of Minorities","minors":{"102":"Economic Development","190":"Investments in Public Sector and other","277":"Education","282":"Health","283":"Housing","800":"Other expenditure"}},
        "80":{"name":"General","minors":{"190":"Investments in Public Sector and other","800":"Other expenditure"}}
    }},
    "4235":{"name":"Capital Outlay on Social Security and Welfare","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Rehabilitation 101 Dandakamaya Development Scheme","minors":{"105":"Repatriates from Sri Lanka","109":"Development of Andaman and Nicobar Islands","140":"Rehabilitation of repatriates from other","201":"Other Rehabilitation Schemes","800":"Other Expenditure"}},
        "02":{"name":"Social Welfare","minors":{"101":"Welfare of handicapped","102":"Child Welfare","103":"Women's Welfare","104":"Welfare of aged, infirm and destitute","105":"Prohibition","106":"Correctional Services","190":"Investments in Public Sector and other","800":"Other expenditure"}},
        "60":{"name":"Other Social Security and","minors":{"800":"Other expenditure"}}
    }},
    "4236":{"name":"Capital Outlay on Nutrition","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Production of Nutritious","minors":{"190":"Investments in Public Sector and other","800":"Other expenditure"}},
        "02":{"name":"Distribution of Nutritious","minors":{"190":"Investments in public sector and other","800":"Other expenditure"}},
        "80":{"name":"General","minors":{"190":"Investments in Public sector and other","800":"Other expenditure"}}
    }},
    "4250":{"name":"Capital Outlay on other Social Services","sub_majors":{
        "00":{"name":"General","minors":{"101":"Natural Calamities","201":"Labour","203":"Employment","800":"Other expenditure"}}
    }},
    "4401":{"name":"Capital Outlay on Crop Husbandry","sub_majors":{
        "00":{"name":"General","minors":{"101":"Farming Cooperatives","102":"Food Grains Crops","103":"Seeds","104":"Agricultural Farms","105":"Manures and Fertilisers","107":"Plant Protection","108":"Commercial Crops","109":"Extension and Farmers’ Training","111":"Agriculture Economics and Statistics","112":"Development of Pulses","113":"Agricultural Engineering","114":"Development of Oil Seeds","119":"Horticulture and Vegetable Crops","190":"Investments in Public Sector and other","800":"Other expenditure"}}
    }},
    "4402":{"name":"Capital Outlay on Soil and Water Conservation","sub_majors":{
        "00":{"name":"General","minors":{"101":"Soil Survey and Testing","102":"Soil Conservation","203":"Land Reclamation and Development","800":"Other expenditure"}}
    }},
    "4403":{"name":"Capital Outlay on Animal Husbandry","sub_majors":{
        "00":{"name":"General","minors":{"101":"Veterinary Services and Animal Health","102":"Cattle and Buffalo Development","103":"Poultry Development","104":"Sheep and Wool Development","105":"Piggery Development","106":"Other Live Stock Development","107":"Fodder and Feed Development","109":"Extension and Training","111":"Meat Processing","190":"Investments in Public Sector and Other","800":"Other expenditure"}}
    }},
    "4404":{"name":"Capital Outlay on Dairy Development","sub_majors":{
        "00":{"name":"General","minors":{"102":"Dairy Development Projects","109":"Extension and Training (Each Milk supply","190":"Investments in Public Sector and other","800":"Other expenditure"}}
    }},
    "4405":{"name":"Capital Outlay on Fisheries","sub_majors":{
        "00":{"name":"General","minors":{"001":"Direction and Administration","101":"Inland Fisheries","102":"Estuarine/Brackish Water Fisheries","103":"Marine Fisheries","104":"Fishing Harbour and Landing Facilities","105":"Processing, Preservation and Marketing","109":"Extension and Training","190":"Investments in Public Sector and other","191":"Fishermen's Cooperatives","800":"Other expenditure"}}
    }},
    "4406":{"name":"Capital Outlay on Forestry and Wild Life","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Forestry","minors":{"070":"Communication and Buildings","101":"Forest Conservation, Development and","102":"Social and Farm Forestry","105":"Forest Produce","112":"Rosin and Turpentine Factories","190":"Investments in Public Sector and other","800":"Other expenditure"}},
        "02":{"name":"Environmental Forestry","minors":{"110":"Wildlife","111":"Zoological Park","112":"Public Gardens","800":"Other expenditure"}}
    }},
    "4407":{"name":"Capital Outlay on Plantations","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Tea","minors":{"004":"Research and Development","190":"Investments in Public Sector and other","800":"Other Expenditure"}},
        "02":{"name":"Coffee","minors":{"004":"Research and Development","190":"Investments in Public Sector and other","800":"Other expenditure"}},
        "03":{"name":"Rubber","minors":{"004":"Research and Development","190":"Investments in Public Sector and other","800":"Other expenditure"}},
        "04":{"name":"Spices","minors":{"004":"Research and Development","190":"Investments in Public Sector and other","800":"Other expenditure"}},
        "60":{"name":"Others","minors":{"310":"Jute","811":"Coconuts","813":"Cashew","822":"Cinchona","829":"Areca nut","830":"Tobacco"}}
    }},
    "4408":{"name":"Capital Outlay on Food Storage and Warehousing","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Food","minors":{"101":"Procurement and Supply","103":"Food processing","190":"Investments in Public Sector and other","800":"Other expenditure"}},
        "02":{"name":"Storage and Warehousing","minors":{"101":"Rural Godown programmes","190":"Investments in Public sector and other","800":"Other expenditure"}}
    }},
    "4415":{"name":"Capital Outlay on Agricultural Research and Education","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Crop Husbandry","minors":{"004":"Research","277":"Education","800":"Other expenditure"}},
        "02":{"name":"Soil and Water","minors":{"004":"Research","277":"Education","800":"Other expenditure"}},
        "03":{"name":"Animal Husbandry","minors":{"004":"Research","277":"Education","800":"Other expenditure"}},
        "04":{"name":"Dairy Development","minors":{"004":"Research","277":"Education","800":"Other expenditure"}},
        "05":{"name":"Fisheries","minors":{"004":"Research","277":"Education","800":"Other Expenditure"}},
        "06":{"name":"Forestry","minors":{"004":"Research","277":"Education","800":"Other expenditure"}},
        "07":{"name":"Plantations","minors":{"004":"Research","277":"Education","800":"Other expenditure"}},
        "80":{"name":"General","minors":{"004":"Research","277":"Education","800":"Other expenditure"}}
    }},
    "4416":{"name":"Investments in Agricultural Financial Institutions","sub_majors":{
        "00":{"name":"General","minors":{"190":"Investments in Public sector and other","200":"Other Investments"}}
    }},
    "4425":{"name":"Capital Outlay on Co-operation","sub_majors":{
        "00":{"name":"General","minors":{"001":"Direction and Administration","003":"Training","004":"Research and Evaluation","106":"Investments in multi-purpose Rural","107":"Investments in Credit Cooperatives","108":"Investments in other Cooperatives","190":"Investments in Public Sector and other","200":"Other Investments"}}
    }},
    "4435":{"name":"Capital Outlay on other Agricultural Programmes","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Marketing and Quality","minors":{"800":"Other Receipts or Expenditure"}},
        "60":{"name":"Others Each programme not covered elsewhere will be","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "4515":{"name":"Capital Outlay on other Rural Development Programmes","sub_majors":{
        "00":{"name":"General","minors":{"101":"Panchayati Raj","102":"Community Development","103":"Rural Development","800":"Other expenditure"}}
    }},
    "4551":{"name":"Capital Outlay on Hill Areas","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Western Ghats","minors":{"800":"Other Receipts or Expenditure"}},
        "60":{"name":"Other Hill Areas","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "4552":{"name":"Capital Outlay on North Eastern Areas","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "4575":{"name":"Capital Outlay on other Special Areas Programmes","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Dangs District","minors":{"800":"Other Receipts or Expenditure"}},
        "02":{"name":"Backward Areas","minors":{"800":"Other Receipts or Expenditure"}},
        "03":{"name":"Tribal Areas","minors":{"800":"Other Receipts or Expenditure"}},
        "04":{"name":"Ladakh Autonomous Hill","minors":{"800":"Other Receipts or Expenditure"}},
        "05":{"name":"Jharkhand Area Autonomous","minors":{"800":"Other Receipts or Expenditure"}},
        "06":{"name":"Border Area Development","minors":{"800":"Other Receipts or Expenditure"}},
        "60":{"name":"Others","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "4700":{"name":"Capital Outlay on Major Irrigation","sub_majors":{
        "00":{"name":"General","minors":{"001":"Direction and Administration","052":"Machinery and Equipment","101":"Works related to Irrigation","799":"Suspense","800":"Other Expenditure"}},
        "80":{"name":"General","minors":{"001":"Direction and Administration","002":"Data Collection","003":"Training","004":"Research","005":"Survey and Investigation","052":"Machinery and Equipment","190":"Investment in Public Sector and Other","799":"Suspense","800":"Other Expenditure"}}
    }},
    "4701":{"name":"Capital Outlay on Medium Irrigation","sub_majors":{
        "00":{"name":"General","minors":{"001":"Direction and Administration","052":"Machinery and Equipment","101":"Works related to Irrigation","799":"Suspense","800":"Other Expenditure"}},
        "80":{"name":"General","minors":{"001":"Direction and Administration","002":"Data Collection","003":"Training","004":"Research","005":"Survey and Investigation","052":"Machinery and Equipment","190":"Investment in Public Sector and Other","799":"Suspense","800":"Other Expenditure"}}
    }},
    "4702":{"name":"Capital Outlay on Minor Irrigation","sub_majors":{
        "00":{"name":"General","minors":{"101":"Surface Water","102":"Ground Water","103":"Micro Irrigation","800":"Other Expenditure"}}
    }},
    "4705":{"name":"Capital Outlay on Command Area Development","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "4711":{"name":"Capital Outlay on Flood Control Projects","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Flood Control","minors":{"001":"Direction and Administration","050":"Land","052":"Machinery and Equipment","103":"Civil Works","799":"Suspense","800":"Other Expenditure"}},
        "02":{"name":"Anti-sea Erosion Projects","minors":{"001":"Direction and Administration","050":"Land","052":"Machinery and Equipment","103":"Civil Works","799":"Suspense","800":"Other Expenditure"}},
        "03":{"name":"Drainage","minors":{"001":"Direction and Administration","050":"Land","052":"Machinery and Equipment","103":"Civil Works","799":"Suspense","800":"Other Expenditure"}}
    }},
    "4801":{"name":"Capital Outlay on Power Projects","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Hydel Generation","minors":{"001":"Direction and Administration","052":"Machinery and Equipment","190":"Investments in Public Sector and other","799":"Suspense","800":"Other Expenditure"}},
        "02":{"name":"Thermal Power","minors":{"001":"Direction and Administration","052":"Machinery and Equipment","190":"Investments in Public Sector and other","799":"Suspense","800":"Other Expenditure"}},
        "03":{"name":"Nuclear Power","minors":{"001":"Direction and Administration","052":"Machinery and Equipment","102":"Fuel","103":"Waste Management","104":"Fast Breeder Reactor","105":"Power Project of Atomic Energy","190":"Investments in Public Sector and other","799":"Suspense","800":"Other Expenditure"}},
        "04":{"name":"Diesel/Gas Power","minors":{"001":"Direction and Administration","052":"Machinery and Equipment","190":"Investments in Public Sector and other","799":"Suspense","800":"Other Expenditure"}},
        "05":{"name":"Transmission and","minors":{"001":"Direction and Administration","052":"Machinery and Equipment","190":"Investments in Public Sector and other","799":"Suspense","800":"Other Expenditure"}},
        "06":{"name":"Rural Electrification","minors":{"001":"Direction and Administration","052":"Machinery and Equipment","190":"Investments in Public Sector and other","799":"Suspense","800":"Other Expenditure"}},
        "80":{"name":"General","minors":{"001":"Direction and Administration","003":"Training","004":"Research and Development","101":"Investments in State Electricity Boards","190":"Investment in Public Sector and Other","800":"Other Expenditure"}}
    }},
    "4802":{"name":"Capital Outlay on Petroleum","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Exploration and","minors":{"190":"Investments in Public Sector and other","800":"Other Expenditure"}},
        "02":{"name":"Refining and Marketing of","minors":{"190":"Investments in Public Sector and other","800":"Other Expenditure"}},
        "03":{"name":"Sovereign Strategic","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "4803":{"name":"Capital Outlay on Coal and Lignite","sub_majors":{
        "00":{"name":"General","minors":{"190":"Investments in public sector and other","800":"Other Expenditure"}}
    }},
    "4810":{"name":"Capital Outlay on New and Renewable Energy","sub_majors":{
        "00":{"name":"General","minors":{"101":"New and Renewable Energy Programmes &","600":"Others"}}
    }},
    "4851":{"name":"Capital Outlay on Village and Small Industries","sub_majors":{
        "00":{"name":"General","minors":{"101":"Industrial Estates","102":"Small scale Industries","103":"Handloom Industries","104":"Handicraft Industries","105":"Khadi and Village Industries","106":"Coir Industries","107":"Sericulture Industries","108":"Power loom Industries","109":"Composite Village and Small Industries","200":"Other village Industries","800":"Other Expenditure"}}
    }},
    "4852":{"name":"Capital Outlay on Iron and Steel Industries","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Mining","minors":{"004":"Research and Development","190":"Investments in public sector and other","800":"Other expenditure"}},
        "02":{"name":"Manufacture","minors":{"004":"Research and Development","190":"Investments in public sector and other","800":"Other Expenditure"}}
    }},
    "4853":{"name":"Capital Outlay on Non-ferrous Mining and Metallurgical Industries","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Mineral Exploration and","minors":{"004":"Research and Development","102":"Mineral Exploration","190":"Investments in public sector and other","800":"Other Expenditure"}},
        "02":{"name":"Non-Ferrous Metals","minors":{"004":"Research and Development","190":"Investments in public sector and other","800":"Other Expenditure"}},
        "60":{"name":"Other Mining and","minors":{"004":"Research and Development","190":"Investments in Public sector and other","800":"Other Expenditure"}}
    }},
    "4854":{"name":"Capital Outlay on Cement and Non-metallic Mineral Industries","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Cement","minors":{"004":"Research and Development","190":"Investments in Public sector and other","800":"Other Expenditure"}},
        "60":{"name":"Others","minors":{"004":"Research and Development","190":"Investments in Public sector and other","800":"Other Expenditure"}}
    }},
    "4855":{"name":"Capital Outlay on Fertilizer Industries","sub_majors":{
        "00":{"name":"General","minors":{"004":"Research and Development","101":"Investments in Cooperative Fertilizer Factories","190":"Investment in Public sector and other","800":"Other Expenditure"}}
    }},
    "4856":{"name":"Capital Outlay on Petro-Chemical Industries","sub_majors":{
        "00":{"name":"General","minors":{"004":"Research & Development","190":"Investments in Public Sector and other","200":"Other Investments"}}
    }},
    "4857":{"name":"Capital Outlay on Chemicals and Pharmaceutical Industries","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Chemical and Pesticides","minors":{"004":"Research and Development","190":"Investment in Public Sector and other","800":"Other Expenditure"}},
        "02":{"name":"Drugs and","minors":{"004":"Research and Development","190":"Investment in Public Sector and other","800":"Other Expenditure"}}
    }},
    "4858":{"name":"Capital Outlay on Engineering Industries","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Electrical Engineering","minors":{"004":"Research and Development","190":"Investment in Public sector and other","800":"Other Expenditure"}},
        "02":{"name":"Other Industrial","minors":{"004":"Research and Development","190":"Investments in Public Sector and other","800":"Other Expenditure"}},
        "03":{"name":"Transport Equipment","minors":{"004":"Research and Development","190":"Investment in Public Sector and Other","800":"Other Expenditure"}},
        "04":{"name":"Ship-Building Industries","minors":{"004":"Research and Development","190":"Investment in Public Sector and Other","800":"Other Expenditure"}},
        "05":{"name":"Air Craft Industries","minors":{"004":"Research and Development","190":"Investment in Public Sector and Other","800":"Other Expenditure"}},
        "60":{"name":"Other Engineering","minors":{"004":"Research and Development","190":"Investment in Public sector and other","800":"Other Expenditure"}}
    }},
    "4859":{"name":"Capital Outlay on Telecommunication and Electronic Industries","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Telecommunications","minors":{"004":"Research and Development","190":"Investment in Public Sector and other","800":"Other Expenditure"}},
        "02":{"name":"Electronics","minors":{"004":"Research and Development","190":"Investment in Public Sector and Other","800":"Other Expenditure"}}
    }},
    "4860":{"name":"Capital Outlay on Consumer Industries","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Textiles","minors":{"004":"Research and Development","190":"Investments in Public Sector and other","800":"Other Expenditure"}},
        "03":{"name":"Leather","minors":{"004":"Research and Development","190":"Investments in Public Sector and other","800":"Other Expenditure"}},
        "04":{"name":"Sugar","minors":{"004":"Research and Development","190":"Investments in Public Sector and other","800":"Other Expenditure"}},
        "05":{"name":"Paper and Newsprint","minors":{"004":"Research and Development","190":"Investments in Public Sector and other","800":"Other Expenditure"}},
        "60":{"name":"Others","minors":{"101":"Edible Oils","102":"Foods and Beverages","206":"Distilleries","212":"Soap","213":"Plastics","214":"Toilet Preparation","216":"Photo Films","217":"Jute","218":"Salt","600":"Others"}}
    }},
    "4861":{"name":"Capital Outlay on Atomic Energy Industries","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Heavy Water","minors":{"204":"Heavy Water Production","207":"Feed Stock Materials","208":"Improvements/modifications to Heavy Water","209":"Housing Colonies for Heavy Water Plants.","800":"Other Expenditure"}},
        "02":{"name":"Atomic Minerals","minors":{"201":"Atomic Mineral Division","800":"Other Expenditure"}},
        "03":{"name":"Atomic Energy Industries","minors":{"212":"Industrial Projects of Atomic Energy"}},
        "60":{"name":"Others","minors":{"103":"Thorium Extraction","105":"Waste Treatment Facility","190":"Investments in Public sector and other","201":"Bhabha Atomic Research Centre","202":"Nuclear Fuel Complex","203":"Fuel Reprocessing","204":"Radiation","205":"Centre for Advanced Technology.","208":"Rare Earth Development","209":"Nuclear Recycle Board","800":"Other Expenditure"}}
    }},
    "4875":{"name":"Capital Outlay on other Industries","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Opium and Alkaloid","minors":{"107":"Ghazipur Opium Factory","108":"Neemuch Opium Factory","109":"Ghazipur Alkaloid Works","110":"Neemuch Alkaloid Works"}},
        "60":{"name":"Other Industries","minors":{"004":"Research and Development","190":"Investments in Public sector and other","800":"Other Expenditure"}}
    }},
    "4885":{"name":"Other Capital Outlay on Industries and Minerals","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Investments in Industrial","minors":{"190":"Investments in Public sector and other","200":"Other Investments"}},
        "02":{"name":"Development of Backward","minors":{"190":"Investments in Public sector and other","800":"Other Expenditure"}},
        "60":{"name":"Others","minors":{"800":"Other Expenditure"}}
    }},
    "5002":{"name":"Capital Outlay on Indian Railways Commercial Lines","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Capital bearing dividend","minors":{"101":"Manufacturing Suspense","102":"Rolling Stock","103":"Track Renewals","104":"Bridge Works","105":"Taking over of Line Wires from Department of","106":"Electrification Projects","107":"Other Electrical Works Excluding Traction","108":"Machinery and Plant","109":"Workshops including Production Units","110":"Staff Quarters","111":"Amenities for Staff","112":"Passenger Amenities","113":"Other Railway User’s Amenities","114":"Investment in Government Commercial","115":"Signalling and Telecommunication Works","116":"Other Specified Works","117":"Computerisation","118":"Railway Research","120":"New Lines (construction)","121":"Purchase of New Lines","122":"Restoration of Dismantled Lines","123":"Traffic Facilities – Yard Remodelling and","124":"Road Safety Works – Conversion of","125":"Road Safety Works – Conversion of Level","126":"Traction Distribution Works","134":"Gauge Conversion","135":"Doubling","190":"Investment in Government commercial","191":"Investment in Non-Government Undertaking","700":"Miscellaneous Advances","799":"Stores Suspense","901":"Deduct – Credit including Receipt on Capital","902":"Deduct – Amount met from Railway","903":"Deduct- Amount met from Railway","905":"Deduct – Amount met from Railway Pension","906":"Deduct- Amount transferred to major head","907":"Deduct – Amount met from Railway Capital","908":"Deduct – Amount met from Railway Safety","909":"Deduct- Amount met from Special Railway"}},
        "02":{"name":"Capital Free of Dividend","minors":{"119":"Metro Transport Project","120":"New Lines (Construction)"}},
        "03":{"name":"Capital Outlay","minors":{"101":"Manufacturing Suspense","102":"Rolling Stock","103":"Track Renewals","104":"Bridge Works","105":"Electrification Projects","106":"Other Electrical Works including Traction","107":"Machinery and Plant","108":"Workshops including Production Units","109":"Staff Welfare","110":"Customer Amenities","111":"Signaling and Telecommunication Works","112":"Other Specified Works","113":"Computerisation","114":"Railway Research","115":"New Lines","116":"Restoration of Dismantled Lines","117":"Traffic Facilities-Yard Remodeling and Others","118":"Road Safety Works-Conversion of Unmanned","119":"Road Safety Works-Conversion of Level","120":"Gauge Conversion","121":"Doubling","122":"Metro Transport Project","123":"Security Related Works","190":"Investment in PSU/JV/SPV etc. (Government","700":"Miscellaneous Advances","799":"Stores Suspense","901":"Deduct-Credit including Receipt on Capital","902":"Deduct-Amount met from Railway","903":"Deduct-Amount met from Railway","905":"Deduct-Amount met from Railway Pension","906":"Deduct-Amount transferred to Major Head","907":"Deduct-Amount met from Railway Capital","908":"Deduct-Amount met from Railway Safety"}},
        "80":{"name":"General","minors":{"797":"Transfer to Major Head ‘8230-Special Railway"}}
    }},
    "5003":{"name":"Capital Outlay on Indian Railways Strategic Lines","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Capital bearing Dividend","minors":{"101":"Manufacturing Suspense","102":"Rolling Stock","103":"Track Renewals","104":"Bridge Works","105":"Taking over of Line Wires from Department of","106":"Electrification Projects","107":"Other Electrical Works Excluding Traction","108":"Machinery and Plant","109":"Workshops including Production Units","110":"Staff quarters","111":"Amenities for Staff","112":"Passenger Amenities","113":"Other Railway User’s Amenities","115":"Signaling and Telecommunication Works","116":"Other Specified Works","117":"Computerisation","118":"Railway Research","120":"New Lines (construction)","121":"Purchase of New Lines","122":"Restoration of Dismantled Lines","123":"Traffic Facilities – Yard Remodelling and","124":"Road Safety Works – Conversion of","125":"Road Safety Works – Conversion of Level","126":"Traction Distribution Works","134":"Gauge conversion","135":"Doubling","700":"Miscellaneous Advances","799":"Stores Suspense","901":"Deduct – Credit including Receipt on Capital","902":"Deduct – Amount met from Railway","903":"Deduct- Amount met from Railway","905":"Deduct – Amount met from Railway Pension","906":"Deduct- Amount transferred to major head","907":"Deduct – Amount met from Railway Capital","908":"Deduct – Amount met from Railway Safety","909":"Deduct- amount met from Special Railway"}},
        "03":{"name":"Capital Outlay","minors":{"101":"Manufacturing Suspense","102":"Rolling Stock","103":"Track Renewals","104":"Bridge Works","105":"Electrification Projects","106":"Other Electrical Works including Traction","107":"Machinery and Plant","108":"Workshops including Production Units","109":"Staff Welfare","110":"Customer Amenities","111":"Signaling and Telecommunication Works","112":"Other Specified Works","113":"Computerisation","114":"Railway Research","115":"New Lines","116":"Restoration of Dismantled Lines","117":"Traffic Facilities-Yard Remodeling and Others","118":"Road Safety Works-Conversion of Unmanned","119":"Road Safety Works-Conversion of Level","120":"Gauge Conversion","121":"Doubling","123":"Security Related Works","700":"Miscellaneous Advances","799":"Stores Suspense","901":"Deduct-Credit including Receipt on Capital","902":"Deduct-Amount met from Railway","903":"Deduct-Amount met from Railway","905":"Deduct-Amount met from Railway Pension","906":"Deduct-Amount transferred to Major Head","907":"Deduct-Amount met from Railway Capital","908":"Deduct-Amount met from Railway Safety"}},
        "80":{"name":"General","minors":{"797":"Transfer to Major Head 8230-Special Railway"}}
    }},
    "5051":{"name":"Capital Outlay on Ports and Light Houses","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Major Ports 001 Direction and Administration","minors":{"800":"Other Receipts or Expenditure"}},
        "02":{"name":"Minor Ports","minors":{"200":"Other Small Ports"}},
        "03":{"name":"Light Houses and light","minors":{"101":"Construction and Development of Light","103":"Construction and Development of other","799":"Suspense","800":"Other Expenditure"}},
        "80":{"name":"General","minors":{"001":"Direction and Administration","003":"Training","004":"Research and Development","190":"Investments in Public Sector and other","800":"Other Expenditure"}}
    }},
    "5052":{"name":"Capital Outlay on Shipping","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Overseas Shipping","minors":{"190":"Investments in Public sector and other","201":"Acquisition and Expansion of Tonnage","800":"Other Expenditure"}},
        "02":{"name":"Coastal Shipping","minors":{"190":"Investments in public sector and other","201":"Acquisition and Expansion of Tonnage","800":"Other Expenditure"}},
        "80":{"name":"General","minors":{"190":"Investments in public sector and other","201":"Acquisition and Expansion of Tonnage","800":"Other Expenditure"}}
    }},
    "5053":{"name":"Capital Outlay on Civil Aviation","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Air Services","minors":{"190":"Investments in public sector and other","800":"Other Expenditure"}},
        "02":{"name":"Air Ports","minors":{"102":"Aerodromes","190":"Investments in Public Sector and Other","800":"Other Expenditure"}},
        "60":{"name":"Other Aeronautical","minors":{"052":"Machinery and Equipment","101":"Communications","102":"Navigation and Air Route Services","103":"Safety","104":"Traffic Control","800":"Other Expenditure"}},
        "80":{"name":"General","minors":{"003":"Training and Education","004":"Research and Development","101":"Inspection","102":"Civil Aviation Security","283":"Housing","799":"Suspense","800":"Other Expenditure"}}
    }},
    "5054":{"name":"Capital Outlay on Roads and Bridges","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"National Highways","minors":{"052":"Machinery & Equipment","101":"Permanent Bridges","337":"Road Works","799":"Suspense","800":"Other Expenditure"}},
        "02":{"name":"Strategic and Border","minors":{"052":"Machinery and Equipment","101":"Bridges","337":"Road works","799":"Suspense","800":"Other Expenditure"}},
        "03":{"name":"State Highways","minors":{"052":"Machinery and Equipment","101":"Bridges","337":"Road works","799":"Suspense","800":"Other Expenditure"}},
        "04":{"name":"District & Other Roads","minors":{"101":"Bridges","337":"Road works","800":"Other Expenditure"}},
        "05":{"name":"Roads","minors":{"052":"Machinery and Equipment Inter-State or","101":"Bridges","337":"Roads Works","799":"Suspense","800":"Other Expenditure."}},
        "80":{"name":"General","minors":{"003":"Training","004":"Research","190":"Investments in public sector and the","800":"Other Expenditure"}}
    }},
    "5055":{"name":"Capital Outlay on Road Transport","sub_majors":{
        "00":{"name":"General","minors":{"050":"Lands and Buildings","102":"Acquisition of Fleet","103":"Workshop Facilities","190":"Investments in Public sector and other","799":"Suspense","800":"Other Expenditure"}}
    }},
    "5056":{"name":"Capital Outlay on Inland and Water Transport","sub_majors":{
        "00":{"name":"General","minors":{"101":"Landing Facilities","102":"Workshop Facilities","104":"Navigation","190":"Investments in Public Sector and other","800":"Other Expenditure"}}
    }},
    "5075":{"name":"Capital Outlay on other Transport Services","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"River Training Works","minors":{"201":"Farakka Project","600":"Other River Training Works"}},
        "60":{"name":"Others","minors":{"190":"Investments in Public Sector and other","800":"Other Expenditure"}}
    }},
    "5201":{"name":"Capital Outlay on Postal Services","sub_majors":{
        "00":{"name":"General","minors":{"003":"Training","101":"Postal Network","104":"Mechanistion and Modernisation of Postal","202":"Administrative Offices","203":"Staff Quarters","204":"R.M.S.Vans","205":"Civil Engineering Suspense","901":"Deduct amount met from - Capital Reserve","902":"Deduct amount met from - Depreciation on"}}
    }},
    "5225":{"name":"Capital Outlay on Telecommunication Services","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Telegraph and Telex","minors":{"201":"Telegraphs Offices","202":"Telex System"}},
        "02":{"name":"Local Telephone systems","minors":{"201":"Telephone Exchange (Automatic)","202":"Telephone Exchanges (Manual)","204":"Indian Mobile Personal","205":"Inet and Internet"}},
        "03":{"name":"Long distance switching","minors":{"201":"Trunk Automatic Exchanges","202":"STD and other trunk dialing systems","203":"Manual Trunk Exchanges"}},
        "04":{"name":"Long distance","minors":{"201":"Coaxial cable systems","202":"Other Trunk cable systems","203":"Microwave Radio Relay systems","204":"U.H.F. and V.H.F. Relay Systems","205":"Open Wire and Courier Systems","206":"H.F. Radio systems","207":"Voice Frequency Telegraphy","208":"Satellite Schemes","209":"Optical Fibers Cable System","210":"Village Public Telephones","799":"Suspense"}},
        "05":{"name":"Ancillary Systems","minors":{"201":"Telecommunication Engineering","202":"Training Centres","203":"Technical and Development Circles","204":"Stores Depots","205":"Telecommunication Factories","206":"Telecommunication Industries","207":"Posts and Telegraphs Civil","208":"Telecommunication computer system","209":"Quality Assistance Circle"}},
        "06":{"name":"Telecommunication","minors":{"001":"Direction and Administration","003":"Training","004":"Research & Development","190":"Investments in Public Sector and other","201":"OFC based network for Defence","796":"Tribal Area Sub-plan","800":"Other Expenditure"}},
        "60":{"name":"Other Lands and","minors":{"203":"Staff Quarters"}},
        "80":{"name":"General","minors":{"102":"Stores suspense Account","103":"Manufacturing Suspense Account","190":"Investment in Public sector and other","201":"Civil Engineering Stores Suspense","800":"Other Expenditure","901":"Deduct-Amount met from advance","902":"Deduct- Expenditure met from Capital","903":"Deduct- Depreciation historical cost","904":"Deduct-Amount transferred from","905":"Deduct-Amount met from Deposits on","906":"Deduct-Amount met from Deposits"}}
    }},
    "5252":{"name":"Capital Outlay on Satellite System","sub_majors":{
        "00":{"name":"General","minors":{"201":"Project Management","202":"Launch Services","203":"Space Crafts","204":"Master Control Facility","283":"Housing","800":"Other Expenditure"}}
    }},
    "5275":{"name":"Capital Outlay on other Communication Services","sub_majors":{
        "00":{"name":"General","minors":{"101":"Other Communication Facilities","190":"Investments in Public Sector and other","800":"Other Expenditure"}}
    }},
    "5401":{"name":"Capital Outlay on Atomic Energy Research","sub_majors":{
        "00":{"name":"General","minors":{"201":"Bhabha Atomic Research Centre","202":"Indira Gandhi Centre for Atomic Research","205":"Pilot Plants","206":"Centre for Advanced Technology","283":"Housing","400":"Other Research Facilities","401":"Research Projects of Atomic Energy","800":"Other Expenditure"}}
    }},
    "5402":{"name":"Capital Outlay on Space Research","sub_majors":{
        "00":{"name":"General","minors":{"052":"Machinery and Equipment","101":"Space Technology","102":"Space Applications","103":"Space Science","105":"Indian National Satellite Systems (INSAT)","283":"Housing","800":"Other Expenditure"}}
    }},
    "5403":{"name":"Capital Outlay on Earth System Science","sub_majors":{
        "00":{"name":"General","minors":{"003":"Training","004":"Research and Development","101":"Oceanographic Survey","102":"Antarctic Research","103":"Polymetallic Nodules Programme Research","105":"Research and Operations","800":"Other Expenditure"}}
    }},
    "5425":{"name":"Capital Outlay on other Scientific and Environmental Research","sub_majors":{
        "00":{"name":"General","minors":{"201":"Survey of India","208":"Ecology and Environment","600":"Other Services","800":"Other Expenditure"}}
    }},
    "5452":{"name":"Capital Outlay on Tourism","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Tourist Infrastructure","minors":{"101":"Tourist Centre","102":"Tourist Accommodation","103":"Tourist Transport","190":"Investments in Public Sector and other","800":"Other Expenditure"}},
        "80":{"name":"General","minors":{"003":"Training","104":"Promotion and Publicity","190":"Investment in Public Sector and other","800":"Other Expenditure"}}
    }},
    "5453":{"name":"Capital Outlay on Foreign Trade and Export Promotion","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Kandla Special Economic","minors":{"001":"Direction and Administration","051":"Construction and Development"}},
        "02":{"name":"Santacruz Special","minors":{"001":"Direction and Administration","051":"Construction and Development"}},
        "03":{"name":"EPZ (Salt Lake)","minors":{"001":"Direction and Administration","051":"Construction and Development"}},
        "04":{"name":"FALTA (EPZ)","minors":{"001":"Direction and Administration","051":"Construction and Development"}},
        "05":{"name":"Madras EPZ","minors":{"001":"Direction and Administration","051":"Construction and Development"}},
        "06":{"name":"Cochin Special Economic","minors":{"001":"Direction and Administration","051":"Construction and Development"}},
        "07":{"name":"NOIDAEPZ","minors":{"001":"Direction and Administration","051":"Construction and Development"}},
        "08":{"name":"New (EPZ)","minors":{"800":"Other Receipts or Expenditure"}},
        "80":{"name":"General","minors":{"190":"Investments in Public Sector and other","800":"Other Expenditure"}}
    }},
    "5455":{"name":"Capital Outlay on Meteorology","sub_majors":{
        "00":{"name":"General","minors":{"001":"Direction and Administration","003":"Training","101":"Satellite Service","102":"Observatories and Weather Stations","103":"Research Programmes","200":"Other Meteorological Services","800":"Other Expenditure"}}
    }},
    "5465":{"name":"Investments in General Financial and Trading Institutions","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Investments in General","minors":{"190":"Investments in Public Sector and Other","800":"Other Expenditure"}},
        "02":{"name":"Investment in Trading","minors":{"190":"Investments in Public Sector and Other","800":"Other Expenditure"}}
    }},
    "5466":{"name":"Investment in International Financial Institutions","sub_majors":{
        "00":{"name":"General","minors":{"201":"Investments in the International Bank for","202":"Subscriptions to International Association","203":"Investments in the Asian Development Bank"}}
    }},
    "5467":{"name":"Capital Outlay on Investment of National Investment Fund","sub_majors":{
        "00":{"name":"General","minors":{"101":"Investment of NIF – SBI Funds Management","102":"Investment of NIF – UTI Asset Management","103":"Investment of NIF – Jeevan Bima Sahyog"}}
    }},
    "5475":{"name":"Capital Outlay on other General Economic Services","sub_majors":{
        "00":{"name":"General","minors":{"101":"Land Ceilings (other than agricultural","102":"Civil Supplies","103":"Land Ceiling for Agricultural Land (1)","107":"Census","112":"Statistics","115":"Financial Support for Infrastructure","202":"Compensation to Land holders on abolition of","800":"Other Expenditure"}}
    }},
    "6001":{"name":"Internal Debt of Central Government","sub_majors":{
        "00":{"name":"General","minors":{"101":"Market Loans","103":"Treasury Bills and connected Securities issued","105":"Securities issued to International Financial","106":"Compensation and other Bonds","107":"Special securities issued to Reserve Bank of","108":"182-Days-Treasury Bills","110":"364-Days-Treasury Bills","111":"Gold Bonds 1998","112":"10% Relief Bonds, 1993","113":"12.08% Government of India Compensation","114":"Ways & Means Advances from Reserve Bank","115":"14 Day Treasury Bills","116":"28 Day Treasury Bills","117":"Marketable Securities Issued In Conversion of","121":"Special Central Government Securities issued","122":"Special Central Government Securities issued","123":"Special Securities issued to Reserve Bank of","124":"Special Securities issued to Reserve Bank of","125":"Special Central Government Securities, issued","126":"Market Stabilization Bill/Bonds (Face Value)","127":"Cash Management Bills","128":"Special Securities issued against securitization","129":"Sovereign Gold Bond Scheme, 2015","130":"Gold Monetisation Scheme, 2015","131":"Recapitalisation Bonds-Public Sector Banks","132":"Recapitalisation Bonds-Other Government","134":"Sovereign Green Bonds","800":"Other Loans"}},
        "20":{"name":"years from the date of discharge of the loans, after which, the balances are","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "6002":{"name":"External Debt","sub_majors":{
        "00":{"name":"General","minors":{"201":"Loans from Abu Dhabi fund for Arab","202":"Loans from the Federal Austrian Government","203":"Loans from the Government of the Kingdom of","204":"Loans from the Government of Canada","205":"Loans from the Government of Czechoslavak","206":"Loans from the Government of Denmark","207":"Loans from the European Economic","208":"Loans from the Government of France","209":"Loans from the Government of Federal","210":"Loans from the Government of Hungarian","211":"Loans from the Government of Iraq","212":"Loans from the Government of Italy","213":"Loans from the International Development","214":"Loans from I.F.A.D.","215":"Loans from International Monetary Fund","216":"Loans from the International Bank for","217":"Loans from the Government of Japan","218":"Loans from Kuwait fund for Arab Economic","219":"Loans from the Govt. of Norway","220":"Loans from the Government of Netherlands","221":"Loans from the O.P.E.C. Special Fund","222":"Loans from the Government of Polish People's","223":"Loans from the Government of Swiss","224":"Loans from Saudi fund for Development","225":"Loan From The Government Of United","226":"Loans from the Agency for International","227":"Loans from the Government of U.S.A. under","228":"Other miscellaneous Loans from the","229":"Loans from the Exim bank of U.S.A.","230":"Loans from the Government of Russian","231":"Loans from the Government of United Arab","232":"Loans from the Central Republic of Yugoslavia","233":"Loans from the Govt. of Sweden","234":"Loans from Swedish Int. Development Agency","235":"Loans from UN","236":"Loans from UNDP","237":"Loans from UNICEF","238":"Loans from WHO","239":"Loans from IAEA, Vienna","240":"Loans from DANIDA","241":"Loans from New Zealand","242":"Loans from the Govt. of Australia","243":"Loans under Colombo Plan","244":"Loans from I.L.O.","245":"Loans from UNFPA","246":"Loans from International Rice Research","247":"Loans from Integrated Rural Development","248":"Loans from International Development","249":"Loans from the Government Qatar in","250":"Loans from Asian Development Bank","251":"Loans from Government of Spain.","252":"Loans from European Investment Bank","253":"Loans from New Development Bank (NDB)","254":"Loans from Asian Infrastructure Investment","255":"Loans from Government of Korea(GoKR)","296":"International Sugar Organisation.","298":"Defence Certificates","299":"Loans for Construction/acquisition of buildings","503":"Debt awaiting adjustment to loans from IDA","504":"Debt awaiting adjustment to loans from","505":"Debt awaiting adjustment to loans from"}}
    }},
    "6003":{"name":"Internal Debt of the State Government","sub_majors":{
        "00":{"name":"General","minors":{"101":"Market Loans","103":"Loans from Life Insurance Corporation of","104":"Loans from General Insurance Corporation of","105":"Loans from the National Bank for Agricultural","106":"Compensation and other Bonds","107":"Loans from the State Bank of India and other","108":"Loans from National Co-operative","109":"Loans from other Institutions","110":"Ways and Means Advances from the Reserve","111":"Special Securities issued to National Small","112":"Special Drawing Facility on 91 Days deposits","800":"Other Loans"}}
    }},
    "6004":{"name":"Loans and Advances from the Central Government","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Non-Plan Loans","minors":{"101":"Loans to cover gap in resources","102":"Share of Small Savings Collections","201":"House Building Advances","800":"Other Loans"}},
        "02":{"name":"Loans for State/Union","minors":{"101":"Block Loans","102":"Loans as Advances Plan Assistance for relief","103":"Loans against External Assistance received in","104":"1984-89 State Plan Loans Consolidated in","105":"State Plan Loans consolidated in terms of"}},
        "03":{"name":"Loans for Central Plan","minors":{"321":"Village and Small Industries","800":"Other Loans"}},
        "04":{"name":"Loans for Centrally","minors":{"800":"Other Receipts or Expenditure"}},
        "05":{"name":"Loans for Special","minors":{"101":"Schemes of North Eastern Council","102":"Development of Border Areas."}},
        "06":{"name":"Ways and Means","minors":{"101":"Ways and Means Advances for Plan Schemes","102":"Ways and Means Advances towards","103":"Ways and Means Advances towards","800":"Other Ways and Means Advance"}},
        "07":{"name":"Pre-1984-85 Loans","minors":{"101":"Rehabilitation of Displaced Persons,","102":"National Loan Scholarship Scheme","103":"Loans to clear overdrafts advanced during","104":"Consolidated Loans to Orissa for Hirakund","105":"Small Savings Loans","106":"Pre-1979-80 consolidated Loans for Productive","107":"Pre-1979-80consolidated loans reconsolidated","108":"1979-84 consolidated Loans","109":"Rehabilitation of Goldsmiths","800":"Other Loans"}},
        "08":{"name":"Centrally Sponsored Schemes","minors":{"101":"Loans to cover gap in resources","201":"House Building Advances"}},
        "09":{"name":"Other Loans for States/Union","minors":{"101":"Block Loans","102":"Schemes of","103":"Loans as Advance Assistance for relief on","104":"External Assistance received in kind","105":"Development of Border Areas","106":"Special Assistance","116":"Additional Central Assistance for Externally","800":"Other Loans"}}
    }},
    "6005":{"name":"External Debt Suspense","sub_majors":{
        "00":{"name":"General","minors":{"101":"Disbursement under Direct Payment"}}
    }},
    "6075":{"name":"Loans for Miscellaneous General Services","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Loans"}}
    }},
    "6202":{"name":"Loans for Education Sports Art and Culture","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"General Education","minors":{"201":"Elementary Education","202":"Secondary Education","203":"University and Higher Education","204":"Adult Education","205":"Languages Development","600":"General"}},
        "02":{"name":"Technical Education","minors":{"103":"Technical Schools","104":"Polytechnics","105":"Engineering/Technical colleges and Institutes","800":"Other Loans"}},
        "03":{"name":"Sports and Youth Services","minors":{"800":"Other Loans"}},
        "04":{"name":"Art and Culture","minors":{"101":"Fine Arts Education","102":"Promotion of Arts and Culture","104":"Archives","105":"Public Libraries","106":"Museums","800":"Other Loans"}},
        "80":{"name":"General","minors":{"800":"Other Loans"}}
    }},
    "6210":{"name":"Loans for Medical and Public Health","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Urban Health Services","minors":{"201":"Drug Manufacture","800":"Other Loans"}},
        "02":{"name":"Rural Health Services","minors":{"800":"Other Receipts or Expenditure"}},
        "03":{"name":"Medical Education,","minors":{"101":"Ayurveda","102":"Homeopathy","103":"Unani","104":"Siddha","105":"Allopathy","200":"Other Systems"}},
        "04":{"name":"Public Health","minors":{"106":"Manufacture of Sera/Vaccine","107":"Public Health Laboratories","282":"Public Health","800":"Other Loans"}},
        "80":{"name":"General","minors":{"800":"Other Loans"}}
    }},
    "6211":{"name":"Loans for Family Welfare","sub_majors":{
        "00":{"name":"General","minors":{"190":"Loans to Public Sector and other Undertakings","800":"Other Loans"}}
    }},
    "6215":{"name":"Loans for Water Supply and Sanitation","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Water Supply","minors":{"101":"Urban Water Supply Programmes","102":"Rural Water Supply Programmes","190":"Loans to Public Sector and other undertakings","800":"Other Loans"}},
        "02":{"name":"Sewerage and Sanitation","minors":{"190":"Loans to Public Sector and other undertakings","800":"Other Loans"}}
    }},
    "6216":{"name":"Loans for Housing","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "02":{"name":"Urban Housing","minors":{"190":"Loans to Public sector and other undertakings","201":"Loans to Housing Boards","800":"Other Loans"}},
        "03":{"name":"Rural Housing","minors":{"190":"Loans to Public sector and other undertakings","201":"Loans to Housing Boards","800":"Other Loans"}},
        "80":{"name":"General","minors":{"190":"Loans to Public sector and other undertakings","201":"Loans to Housing Boards","800":"Other Loans"}}
    }},
    "6217":{"name":"Loans for Urban Development","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"State Capital","minors":{"800":"Other Loans"}},
        "02":{"name":"National Capital Region","minors":{"800":"Other Loans"}},
        "03":{"name":"Integrated Development","minors":{"800":"Other Loans"}},
        "04":{"name":"Slum Area Development","minors":{"800":"Other Loans"}},
        "60":{"name":"Other Urban","minors":{"800":"Other Loans"}}
    }},
    "6220":{"name":"Loans for Information and Publicity","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Films","minors":{"190":"Loans to Public sector and other undertakings","800":"Other Loans"}},
        "60":{"name":"Others","minors":{"190":"Loans to Public Sector and other undertakings","800":"Other Loans"}}
    }},
    "6221":{"name":"Loans for Broadcasting","sub_majors":{
        "00":{"name":"General","minors":{"101":"Loans to Prasar Bharti"}}
    }},
    "6225":{"name":"Loans for Welfare of Scheduled Castes Scheduled Tribes Other Backward Classes and Minorities","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Welfare of Scheduled","minors":{"190":"Loans to Public Sector and other Undertakings","193":"Loans to Voluntary Organisations","800":"Other Loans"}},
        "02":{"name":"Welfare of Scheduled","minors":{"190":"Loans to Public Sector and other Undertakings","193":"Loans to Voluntary organizations","800":"Other Loans"}},
        "03":{"name":"Welfare of Backward","minors":{"190":"Loans to Public Sector and other Undertakings","193":"Loans to Voluntary Organisations","800":"Other Loans"}},
        "04":{"name":"Welfare of Minorities 190 Loans to Public Sector and other Undertakings","minors":{"193":"Loans to Voluntary Organisations","800":"Other Loans"}},
        "80":{"name":"General 800 Other Loans","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "6235":{"name":"Loans for Social Security and Welfare","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Rehabilitation","minors":{"101":"Dandakaranya Development Scheme","102":"Displaced Persons from former West Pakistan","103":"Displaced Persons from former East Pakistan","105":"Repatriates from Sri Lanka","108":"Migrants from Pak held Territories of J&K.","109":"Development of Andaman and Nicobar Islands","110":"Tibetan Refugees","112":"Relief and Rehabilitation of persons affected","140":"Rehabilitation of repatriates from other","200":"Other relief measures","202":"Other rehabilitation schemes","800":"Other Loans"}},
        "02":{"name":"Social Welfare","minors":{"101":"Welfare of handicapped","102":"Child Welfare","103":"Women's Welfare","104":"Welfare of aged, infirm and destitute","105":"Prohibition","106":"Correctional Services","108":"Ex-gratia payments to Indian Nationals for"}}
    }},
    "6245":{"name":"Loans for Relief on account of Natural Calamities","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Drought","minors":{"101":"Gratuitous Relief","102":"Drinking Water Supply","103":"Special Nutrition","104":"Supply of Fodder","105":"Veterinary Care","282":"Public Health","800":"Other Loans","901":"Deduct-Amount met from Natural Calamities","902":"Deduct-Amount met from the Famine Relief"}},
        "02":{"name":"Floods Cyclones","minors":{"101":"Gratuitous Relief","102":"Drinking Water Supply","103":"Special Nutrition","104":"Supply of Fodder","105":"Veterinary Care","106":"Repairs and restoration of damaged roads and","107":"Repairs and restoration of damaged office","108":"Repairs and restoration of damaged Govt.","109":"Repairs and restoration of damaged water","111":"Ex-Gratia payment to bereaved families","112":"Evacuation of population","113":"Repairs/reconstruction of houses","114":"Loans to farmers for purchase of agricultural","115":"Loans to farmers to clear sand/ silt/salinity","116":"Loans to farmers for repairs of damaged tube","117":"Loans to farmers for purchase of livestock","118":"Repairs /replacement of damaged boats and","119":"Loans to artisans for repairs/replacements of","120":"Loans to owners of salt works","121":"Afforestation","122":"Repairs and restoration of damaged irrigation"}}
    }},
    "6250":{"name":"Loans for other Social Services","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Nutrition","minors":{"201":"Production of nutritious foods and Beverages.","202":"Distribution of Nutritious food and Beverages","800":"Other Loans"}},
        "60":{"name":"Others","minors":{"201":"Labour","202":"Loans to Institute Management Committee of","800":"Other Loans"}}
    }},
    "6401":{"name":"Loans for Crop Husbandry","sub_majors":{
        "00":{"name":"General","minors":{"001":"Direction and Administration 3.1, 4.1","003":"Training 3.1","004":"Research/Research & Development","005":"Investigation","050":"Land","051":"Construction","052":"Machinery and Equipment 3.7","150":"Assistance to I.C.A.R.","187":"Assistance to Industries/Companies 3.1","188":"Assistance/Loans to Autonomous Bodies* 3.1, 6.1","190":"Loans to Public Sector and other undertakings","191":"Assistance/Loans to Municipal Corporation* 3.1, 6.1","192":"Assistance/Loans to Municipalities/Municipal 3.1, 6.1","193":"Assistance/Loans to Nagar Panchayats/Notified Area 3.1, 6.1","194":"Loans to Voluntary Organisations 6.1","195":"Loans to Farming Cooperatives","196":"Assistance/Loans to Zila Parishads/District level 3.1, 6.1","197":"Assistance/Loans to Block Panchayats/ Intermediate 3.1, 6.1","198":"Assistance/Loans to Gram Panchayats* 3.1, 6.1","199":"Assistance to Other Non-Government 3.1, 6.1","500":"Receipts Awaiting Transfer to other Minor Heads 2.3","501":"Services and Service Fees 2.1","502":"Expenditure Awaiting Transfer to other 3.1","789":"Development Action Plan for Scheduled Castes 3.8","790":"International Conference/Meeting 3.2","791":"Loss by Exchange/Gain by Exchange*","793":"Special Central Assistance for Scheduled Castes","794":"Special Central Assistance for Tribal sub plan","796":"Development Action Plan for Scheduled Tribes 3.8","797":"Transfer to Reserve Funds/Deposits Accounts* 3.4, 4.4","798":"International Co-operation 3.2","799":"Suspense 3.6","800":"Other Loans","801":"Interest or other earnings from Grantee on unspent 2.5","802":"Interest or other payments to Grantor on unspent 3.11","900":"Code numbers from ‘900’ onwards are always reserved 2.2, 3.4, 3.10,","103":"Seeds","104":"Agricultural Farms","105":"Manures and Fertilisers","106":"High Yielding Varieties Programmes","107":"Plant Protection","108":"Food Grains Crops","109":"Commercial Crops","110":"Scheme for small and marginal farmers and","111":"Agricultural Education","112":"Development of Pulses","113":"Agricultural Engineering","114":"Development of Oil Seeds","119":"Horticulture and Vegetable Crops"}}
    }},
    "6402":{"name":"Loans for Soil and Water Conservation","sub_majors":{
        "00":{"name":"General","minors":{"101":"Soil Survey and Testing","102":"Soil Conservation","203":"Land Reclamations and Development","204":"Water Conservation","800":"Other Loans"}}
    }},
    "6403":{"name":"Loans for Animal Husbandry","sub_majors":{
        "00":{"name":"General","minors":{"102":"Cattle and Buffalo Development","103":"Poultry Development","104":"Sheep and Wool Development","105":"Piggery Development","106":"Other Live Stock Development","107":"Fodder and Feed Development","109":"Extension and Training","190":"Loans to Public Sector and other undertakings","195":"Loans to animal Husbandry Cooperatives","800":"Other Loans"}}
    }},
    "6404":{"name":"Loans for Dairy Development","sub_majors":{
        "00":{"name":"General","minors":{"102":"Dairy Development Projects (Each Milk","190":"Loans to Public Sector and other undertakings","800":"Other Loans"}}
    }},
    "6405":{"name":"Loans for Fisheries","sub_majors":{
        "00":{"name":"General","minors":{"105":"Processing, Preservation and Marketing","106":"Machanisation of fishing crafts","190":"Loans to Public Sector and other Undertakings","800":"Other Loans"}}
    }},
    "6406":{"name":"Loans for Forestry and Wild Life","sub_majors":{
        "00":{"name":"General","minors":{"101":"Forest conservation, Development and","103":"Environmental Forestry and Wild Life","104":"Forestry"}}
    }},
    "6407":{"name":"Loans for Plantations","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Tea","minors":{"190":"Loans to Public Sector and other Undertakings","800":"Other Loans"}},
        "02":{"name":"Coffee","minors":{"190":"Loans to Public Sector and other Undertakings","800":"Other Loans"}},
        "03":{"name":"Rubber","minors":{"190":"Loans to Public Sector and other Undertakings","800":"Other Loans"}},
        "04":{"name":"Spices","minors":{"190":"Loans to Public Sector and other Undertakings","800":"Other Loans"}},
        "60":{"name":"Others","minors":{"533":"Loans for Jute","811":"Loans for Coconuts","813":"Loans for Cashew","829":"Loans for Arecanut"}}
    }},
    "6408":{"name":"Loans for Food Storage and Warehousing","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Food","minors":{"101":"Procurement and Supply","103":"Food processing","190":"Loans to public sector and other undertakings","800":"Other Loans"}},
        "02":{"name":"Storage and Warehousing","minors":{"190":"Loans to public sector and other undertakings","195":"Loans to Cooperatives","800":"Other Loans"}}
    }},
    "6416":{"name":"Loans to Agricultural Financial Institutions","sub_majors":{
        "00":{"name":"General","minors":{"190":"Loans to Public Sector and other undertakings","800":"Other Loans"}}
    }},
    "6425":{"name":"Loans for Co-operation","sub_majors":{
        "00":{"name":"General","minors":{"106":"Loans to Multipurpose Rural Cooperatives","107":"Loans to credit Cooperatives","108":"Loans to other Cooperatives","190":"Loans to public sector and other undertakings"}}
    }},
    "6435":{"name":"Loans for Other Agricultural Programmes","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Marketing and quality","minors":{"101":"Marketing Facilities","102":"Grading and quality control facilities","105":"Forestry","190":"Loans to Public sector and other undertakings","800":"Other Loans"}},
        "60":{"name":"Others","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "6501":{"name":"Loans for Special Programmes for Rural Development","sub_majors":{
        "00":{"name":"General","minors":{"201":"Integrated Rural Development programme","202":"Drought Prone Area Development Programme","203":"Desert Development Programme"}}
    }},
    "6505":{"name":"Loans for Rural Employment","sub_majors":{
        "00":{"name":"General","minors":{"200":"Other Programmes","201":"National Programmes"}}
    }},
    "6506":{"name":"Loans for Land Reforms","sub_majors":{
        "00":{"name":"General","minors":{"104":"Loans to Allottees of surplus Land","800":"Other Loans"}}
    }},
    "6515":{"name":"Loans for other Rural Development Programmes","sub_majors":{
        "00":{"name":"General","minors":{"101":"Panchayati Raj","102":"Community Development","103":"Rural Works Programmes","800":"Other Loans"}}
    }},
    "6551":{"name":"Loans for Hill Areas","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Western Ghats","minors":{"800":"Other Receipts or Expenditure"}},
        "60":{"name":"Other Hill Areas","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "6552":{"name":"Loans for North Eastern Areas","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "6575":{"name":"Loans for other Special Areas Programmes","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Dangs District","minors":{"800":"Other Receipts or Expenditure"}},
        "02":{"name":"Backward Areas","minors":{"800":"Other Receipts or Expenditure"}},
        "03":{"name":"Tribal Areas","minors":{"800":"Other Receipts or Expenditure"}},
        "04":{"name":"Ladakh Autonomous Hill","minors":{"800":"Other Receipts or Expenditure"}},
        "05":{"name":"Jharkand Area","minors":{"800":"Other Receipts or Expenditure"}},
        "06":{"name":"Border Area Development","minors":{"800":"Other Receipts or Expenditure"}},
        "60":{"name":"Others","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "6700":{"name":"Loans for Major Irrigation","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "60":{"name":"Others","minors":{"190":"Loans to Public Sector and other Undertakings","800":"Other loans"}}
    }},
    "6701":{"name":"Loans for Medium Irrigation","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "60":{"name":"Others","minors":{"190":"Loans to Public Sector and other Undertakings","800":"Other loans"}}
    }},
    "6702":{"name":"Loans for Minor Irrigation","sub_majors":{
        "00":{"name":"General","minors":{"101":"Surface Water","102":"Ground Water","800":"Other Loans"}}
    }},
    "6705":{"name":"Loans for Command Area Development","sub_majors":{
        "00":{"name":"General","minors":{"190":"Loans to Public Sector and other undertakings","800":"Other Loans"}}
    }},
    "6711":{"name":"Loans for Flood Control Projects","sub_majors":{
        "00":{"name":"General","minors":{"101":"Anti-sea Erosion","102":"Flood Control","108":"Drainage"}}
    }},
    "6801":{"name":"Loans for Power Projects","sub_majors":{
        "00":{"name":"General","minors":{"190":"Loans to Public Sector and other undertakings","201":"Hydel Generation","202":"Thermal Power Generation","203":"Diesel/gas power generation","204":"Rural Electrification","205":"Transmission and Distribution","206":"Nuclear Power Generation","800":"Other Loans to Electricity Boards"}}
    }},
    "6802":{"name":"Loans for Petroleum","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Exploration and","minors":{"190":"Loans to Public Sector and other undertakings","800":"Other Loans"}},
        "02":{"name":"Refining and Marketing of","minors":{"190":"Loans to Public Sector and other undertakings","800":"Other Loans"}}
    }},
    "6803":{"name":"Loans for Coal and Lignite","sub_majors":{
        "00":{"name":"General","minors":{"190":"Loans to Public sector and other undertakings","800":"Other Loans"}}
    }},
    "6810":{"name":"Loans for New and Renewable Energy","sub_majors":{
        "00":{"name":"General","minors":{"101":"New and Renewable Energy Programmes &","800":"Others"}}
    }},
    "6851":{"name":"Loans for Village and Small Industries","sub_majors":{
        "00":{"name":"General","minors":{"101":"Industrial Estates","102":"Small Scale Industries","103":"Handloom Industries","104":"Handicraft Industries","105":"Khadi and Village Industries","106":"Coir Industries","107":"Sericulture Industries","108":"Powerloom Industries","109":"Composite Village and Small Industries","200":"Other Village Industries"}}
    }},
    "6852":{"name":"Loans for Iron and Steel Industries","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Mining","minors":{"190":"Loans to Public Sector and other undertakings","800":"Other Loans"}},
        "02":{"name":"Manufacture","minors":{"190":"Loans to Public sector and Other undertakings","800":"Other Loans"}}
    }},
    "6853":{"name":"Loans for Non-ferrous Mining and Metallurgical Industries","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Mineral Exploration and","minors":{"800":"Other Loans"}},
        "02":{"name":"Non-Ferrous Metals","minors":{"190":"Loans to public sector and other undertakings","800":"Other Loans"}},
        "60":{"name":"Other mining and","minors":{"800":"Other Loans"}}
    }},
    "6854":{"name":"Loans for Cement and Non-Metallic Mineral Industries","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Cement","minors":{"190":"Loans to Public Sector and other undertakings","800":"Other Loans"}},
        "60":{"name":"Others","minors":{"190":"Loans to Public Sector and other Undertakings","800":"Other Loans"}}
    }},
    "6855":{"name":"Loans for Fertilizer Industries","sub_majors":{
        "00":{"name":"General","minors":{"101":"Loans to Cooperative Fertilizer Factories","190":"Loans to public Sector and other undertakings","800":"Other Loans"}}
    }},
    "6856":{"name":"Loans for Petro-Chemical Industries","sub_majors":{
        "00":{"name":"General","minors":{"190":"Loans for public sector and other undertakings","800":"Other Loans"}}
    }},
    "6857":{"name":"Loans for Chemical and Pharmaceutical Industries","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Chemicals and Pesticides","minors":{"190":"Loans to Public Sector and other undertakings","800":"Other Loans"}},
        "02":{"name":"Drugs and","minors":{"190":"Loans to Public Sector and other undertakings","800":"Other Loans"}}
    }},
    "6858":{"name":"Loans for Engineering Industries","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Electrical Engineering","minors":{"190":"Loans to Public Sector and other undertakings","800":"Other Loans"}},
        "02":{"name":"Other Industrial","minors":{"190":"Loans to Public Sector and other undertakings","800":"Other Loans"}},
        "03":{"name":"Transport Equipment","minors":{"190":"Loans to Public Sector and other undertakings","800":"Other Loans"}},
        "60":{"name":"Other Engineering","minors":{"190":"Loans to Public sector and other undertakings","800":"Other Loans"}}
    }},
    "6859":{"name":"Loans for Telecommunication and Electronic Industries","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Telecommunications","minors":{"190":"Loans to Public Sector and other Undertakings","800":"Other Loans"}},
        "02":{"name":"Electronics","minors":{"190":"Loans to Public Sector and Other Undertakings","800":"Other Loans"}}
    }},
    "6860":{"name":"Loans for Consumer Industries","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Textiles","minors":{"101":"Loans to Co-operative Spinning Mills.","190":"Loans to Public Sector and Other Undertakings","800":"Other Loans"}},
        "03":{"name":"Leather","minors":{"190":"Loans to Public Sector and Other Undertakings","800":"Other Loans"}},
        "04":{"name":"Sugar","minors":{"101":"Loans to Co-operative Sugar Mills.","190":"Loans to Public Sector and Other Undertakings","800":"Other Loans"}},
        "05":{"name":"Paper and Newsprint","minors":{"190":"Loans to Public Sector and Other Undertakings","800":"Other Loans"}},
        "60":{"name":"Others","minors":{"101":"Edible Oils","102":"Foods and Beverages","206":"Distilleries","212":"Soap","213":"Plastics","214":"Toilet Preparation","216":"Photo Films","218":"Salt","317":"Jute","600":"Others"}}
    }},
    "6861":{"name":"Loans for Atomic Energy Industries","sub_majors":{
        "00":{"name":"General","minors":{"104":"Heavy Water","190":"Loans to Public sector and other undertakings","201":"Atomic Minerals","600":"Others"}}
    }},
    "6875":{"name":"Loans for other Industries","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Opium and Alkaloid","minors":{"107":"Ghazipur Opium Factory","108":"Neemuch Opium Factory","109":"Ghazipur Alkaloid Works","110":"Neemuch Alkaloid Works"}},
        "60":{"name":"Other Industries","minors":{"190":"Loans to Public Sector and other","800":"Other Loans"}}
    }},
    "6885":{"name":"Other loans to Industries and Minerals","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Loans to Industrial","minors":{"101":"Loans to Stressed Asset Stabilisation Fund of","190":"Loans to Public Sector and other Undertakings","800":"Other Loans"}},
        "02":{"name":"Development of Backward","minors":{"190":"Loans to Public Sector and other Undertakings","800":"Other Loans"}},
        "60":{"name":"Others","minors":{"201":"Loans under Excise Relief Scheme","800":"Other Loans"}}
    }},
    "7002":{"name":"Loans to Railways","sub_majors":{
        "00":{"name":"General","minors":{"202":"Loans to Railway Development Fund","203":"Deferred Dividend Liability","204":"Loans to Railway Capital Fund","205":"Special Loan for COVID related resource Gap","800":"Other Loans"}}
    }},
    "7051":{"name":"Loans for Ports and Light Houses","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Major Ports A Minor Head for each Major Port","minors":{"190":"Loans to Public Sector and other Undertakings","800":"Other Loans"}},
        "02":{"name":"Minor Ports A Minor Head for each Minor Port","minors":{"190":"Loans to Public Sector and other Undertakings","800":"Other Loans"}},
        "03":{"name":"Light Houses and","minors":{"800":"Other Loans"}},
        "60":{"name":"Others 190 Loans to Public Sector and other Undertakings","minors":{"800":"Other Loans"}}
    }},
    "7052":{"name":"Loans for Shipping","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Overseas Shipping","minors":{"101":"Loans to S.D.F.C.","190":"Loans to Public sector and Other Undertakings"}},
        "02":{"name":"Coastal Shipping","minors":{"101":"Loans to Shipping Development Fund","190":"Loans to Public sector and other Undertakings"}},
        "60":{"name":"Others","minors":{"101":"Loans to Shipping Development Fund","190":"Loans to public sector and other Undertakings"}}
    }},
    "7053":{"name":"Loans for Civil Aviation","sub_majors":{
        "00":{"name":"General","minors":{"190":"Loans to Public Sector and other Undertakings","800":"Other Loans"}}
    }},
    "7055":{"name":"Loans for Road Transport","sub_majors":{
        "00":{"name":"General","minors":{"101":"Loans in Perpetuity to Road Transport","190":"Loans to Public Sector and other undertakings","800":"Other Loans"}}
    }},
    "7056":{"name":"Loans for Inland Water Transport","sub_majors":{
        "00":{"name":"General","minors":{"190":"Loans to Public Sector and other undertakings","800":"Other Loans"}}
    }},
    "7075":{"name":"Loans for other Transport Services","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Roads and Bridges","minors":{"190":"Loans to Public sector and other undertakings","800":"Other Loans"}},
        "60":{"name":"Other Transport Services","minors":{"800":"Other Loans"}}
    }},
    "7225":{"name":"Loans for Telecommunication Services","sub_majors":{
        "00":{"name":"General","minors":{"101":"Loans to Posts and Telegraphs Revenue","190":"Loans to public sector and other undertakings"}}
    }},
    "7275":{"name":"Loans for other Communication Services","sub_majors":{
        "00":{"name":"General","minors":{"190":"Loans to public sector and other undertakings","800":"Other Loans"}}
    }},
    "7425":{"name":"Loans for other Scientific Research","sub_majors":{
        "00":{"name":"General","minors":{"101":"Loans to Scientific bodies for pharmaceutical","190":"Loans to Public Sector and other undertakings","800":"Other Loans"}}
    }},
    "7452":{"name":"Loans for Tourism","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Tourist Infrastructure","minors":{"101":"Tourist Centres","190":"Loans to Public Sector and Other Undertakings","800":"Other Loans"}},
        "60":{"name":"Others","minors":{"190":"Loans to Public Sector and Other Undertakings","800":"Other Loans"}}
    }},
    "7453":{"name":"Loans for Foreign Trade Export Promotion","sub_majors":{
        "00":{"name":"General","minors":{"190":"Loans to Public Sector and other undertakings","800":"Other Loans"}}
    }},
    "7465":{"name":"Loans for General Financial and Trading Institutions","sub_majors":{
        "00":{"name":"General","minors":{"101":"General Financial Institutions","102":"Loans to International Fund for Agricultural","800":"Other Loans","103":"Loans to International Monetary Fund (IMF)"}}
    }},
    "7466":{"name":"Loans to International Financial Institutions","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "7475":{"name":"Loans for other General Economic Services","sub_majors":{
        "00":{"name":"General","minors":{"101":"General Financial Institutions","102":"Trading Institutions","103":"Civil Supplies","104":"Meteorology","800":"Other Loans"}}
    }},
    "7601":{"name":"Loans and Advances to State Governments","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Loans for Non-Plan","minors":{"101":"Loans to cover gap in resources","102":"Share of Small Savings collections","201":"House Building Advances"}},
        "02":{"name":"Loans for State Plan","minors":{"101":"Block Loans","102":"Loans as advance Plan Assistance for relief on","103":"Loans against External Assistance received in","104":"1984-89 State Plan Loans consolidated in term","105":"State Plan Loans consolidated in terms of"}},
        "03":{"name":"Loans for Central Plan","minors":{"201":"Village and Small Industries."}},
        "04":{"name":"Loans for Centrally","minors":{"800":"Other Receipts or Expenditure"}},
        "05":{"name":"Loans for Special Plan","minors":{"101":"Schemes of North Eastern Council","102":"Development of Border Areas."}},
        "06":{"name":"Ways and Means","minors":{"101":"Ways and Means Advances for Plan Schemes","102":"Ways and Means Advances towards","103":"Ways and Means Advances towards","200":"Other Ways and Means Advances"}},
        "07":{"name":"Pre-1984-85 Loans","minors":{"101":"Rehabilitation of Displaced Persons","102":"National Loan Scholarship Scheme","103":"Loans to clear over drafts advanced during","104":"Consolidated Loans to Orissa for Hirakund","105":"Small Savings Loans","106":"Pre-1979-80 Consolidated Loans for","107":"Pre-1979-80 consolidated Loans re-","108":"Pre 1979-84 consolidated loans","109":"Rehabilitation of Goldsmiths","800":"Other Loans"}},
        "08":{"name":"Centrally Sponsored Schemes","minors":{"101":"Loans to cover gap in resources","201":"House Building Advances"}},
        "09":{"name":"Other Loans to States","minors":{"101":"Block Loans","102":"Schemes of North Eastern Council","103":"Loans as Advance Assistance for relief on","104":"External Assistance received in kind","105":"Development of Border Areas","106":"Special Assistance","116":"Additional Central Assistance for Externally","800":"Other Loans"}}
    }},
    "7602":{"name":"Loans and Advances to Union Territory Governments with Legislature","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Loans for Non-Plan 101 Loans to cover gap in resources","minors":{"102":"Share of Small Saving Collections."}},
        "02":{"name":"Loans for Union Territory 101 Block Loans","minors":{"102":"Loans as advance Plan Assistances for relief on","103":"Loans Against External Assistance in kind"}},
        "03":{"name":"Loans for Central Plan 101 Schemes of North Eastern Council","minors":{"800":"Other Receipts or Expenditure"}},
        "04":{"name":"Loans for Centrally","minors":{"800":"Other Receipts or Expenditure"}},
        "05":{"name":"Loans for Special Plan 101 Schemes of North Eastern Council","minors":{"800":"Other Receipts or Expenditure"}},
        "06":{"name":"Centrally Sponsored Schemes","minors":{"101":"Loans to cover gap in resources"}},
        "07":{"name":"Other Loans to Union Territory","minors":{"101":"Block Loans","102":"Schemes of North Eastern Council","103":"Loans as Advance Assistance for relief on","104":"External Assistance received in kind","105":"Development of Border Areas","106":"Special Assistance","800":"Other Loans"}}
    }},
    "7605":{"name":"Advances to Foreign Governments","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "7610":{"name":"Loans to Government Servants etc.","sub_majors":{
        "00":{"name":"General","minors":{"201":"House Building Advances","202":"Advances for purchase of Motor Conveyances","203":"Advances for purchase of other conveyances","204":"Advances for purchase of Computers","800":"Other Advances"}}
    }},
    "7615":{"name":"Miscellaneous Loans","sub_majors":{
        "00":{"name":"General","minors":{"101":"Loans to Contractors for Purchase of","200":"Miscellaneous loans"}}
    }},
    "7810":{"name":"Inter State Settlement","sub_majors":{
        "00":{"name":"General","minors":{"101":"India and Pakistan","102":"India and Burma","103":"India and France","104":"Centre and Tamil Nadu","105":"Centre and Maharashtra","106":"Centre and Karnataka","107":"Centre and Kerala","108":"Centre and Rajasthan","109":"Andhra Pradesh and Karnataka","110":"Andhra Pradesh and Maharashtra","111":"Bihar and West Bengal","112":"Maharashtra and Madhya Pradesh","113":"Maharashtra and Rajasthan","114":"Maharashtra and Karnataka","115":"Maharashtra and Gujarat","116":"Tamil Nadu and Kerala","117":"Madhya Pradesh and Rajasthan","118":"Karnataka and Gujarat","119":"Centre and Punjab","120":"Centre and Andhra Pradesh","121":"Centre and Goa","122":"Madhya Pradesh and Chhattisgarh","123":"Uttar Pradesh and Uttranchal","124":"Bihar and Jharkhand","125":"Andhra Pradesh and Telangana"}}
    }},
    "7999":{"name":"Appropriation to the Contingency Fund","sub_majors":{
        "00":{"name":"General","minors":{"201":"Appropriation to Contingency Fund"}}
    }},
    "8000":{"name":"Contingency Fund","sub_majors":{
        "00":{"name":"General","minors":{"201":"Appropriation from the Consolidated Fund"}}
    }},
    "8001":{"name":"National Savings Deposits","sub_majors":{
        "00":{"name":"General","minors":{"101":"Post Office Savings Account,1981","105":"Post Office Recurring Deposit,1981","106":"Post Office Time Deposits (1 year), 1981.","107":"Post Office Time Deposits (2 year), 1981.","108":"Post Office Time Deposits (3year), 1981.","109":"Post Office Time Deposits (5 year), 1981.","110":"Post Office Monthly Income Account, 1987.","111":"Senior Citizen Savings Scheme, 2004.","112":"Discontinued National Savings Deposit","113":"Sukanya Samriddhi Account","114":"PM CARES for Children"}}
    }},
    "8002":{"name":"National Savings Certificates","sub_majors":{
        "00":{"name":"General","minors":{"101":"Post Office Certificates (1)","104":"Defence Savings Certificates","106":"National Development Bonds","107":"Post Office Certificates (New Series)","108":"Mahila Samman Certificate"}}
    }},
    "8006":{"name":"Public Provident Funds","sub_majors":{
        "00":{"name":"General","minors":{"101":"Public Provident Funds"}}
    }},
    "8007":{"name":"Investments of National Small Savings Fund","sub_majors":{
        "00":{"name":"General","minors":{"101":"Investment in Special Central Government","102":"Investment in Special Central Government","103":"Investment in Special State Government","104":"Investment of sums, received in NSSF on","105":"Investment under other instruments"}}
    }},
    "8008":{"name":"Income and Expenditure of National Small Savings Fund","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Income from Investments","minors":{"101":"Interest on Investment in Special Central","102":"Interest on Investment in Special Central","103":"Interest on Investment in Special State","104":"Interest on Investment in Special Central","105":"Interest on Investments in other instruments"}},
        "02":{"name":"Interest Payments to","minors":{"101":"Interest on National Savings Deposits","102":"Interest on National Savings Certificates","103":"Interest on Public Provident Fund"}},
        "03":{"name":"Management Cost","minors":{"101":"Payment of agency charges to Department of","102":"Payment of agency charges to Public Sector","103":"Payment of agency commission to agents","104":"Cost of Printing"}},
        "04":{"name":"Other Income of NSSF","minors":{"101":"Fees, Charges, Deductions on Various Services","800":"Other Receipts"}}
    }},
    "8009":{"name":"State Provident Funds","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Civil 101 General Provident Funds","minors":{"102":"Contributory Provident Fund","103":"I C S Provident Fund","104":"All India Services Provident Fund"}},
        "02":{"name":"Defence 101 Defence Savings Provident Fund","minors":{"102":"Defence Services Officers Provident Fund","103":"Defence Services Personnel Provident Fund","104":"Indian Ordnance Factories Workmen's","105":"Indian Naval Dockyard Workmen's Provident","106":"Other Miscellaneous Provident Fund"}},
        "03":{"name":"Railways 101 State Railways Provident Fund","minors":{"102":"Transferred Railways Personnel Provident"}},
        "04":{"name":"Interest Suspense 101 Interest Suspense Account","minors":{"800":"Other Receipts or Expenditure"}},
        "60":{"name":"Other Provident Funds 101 Workmen' s Contributory Provident Fund","minors":{"102":"Contributory Provident Pension Fund","103":"Other Miscellaneous Provident Funds"}}
    }},
    "8010":{"name":"Trusts and Endowments","sub_majors":{
        "00":{"name":"General","minors":{"101":"Treasury Note","102":"Endowment By the Late King Of Oudh","104":"Endowments for Charitable and Educational","105":"Other Trusts"}}
    }},
    "8011":{"name":"Insurance and Pension Funds","sub_majors":{
        "00":{"name":"General","minors":{"102":"Family Pension Funds","103":"Central Government Employees' Group","104":"Union Territory Employees' Group Insurance","105":"State Government Insurance Fund","106":"Other Insurance and pension Funds","107":"State Government Employees' Group Insurance"}}
    }},
    "8012":{"name":"Special Deposits and Accounts","sub_majors":{
        "00":{"name":"General","minors":{"101":"Investment of Deposits of U.S Counterpart","102":"Special Securities Issued to Foreign","103":"Special Securities Issued to Rural","104":"Special Securities Issued to Industrial","105":"Special Securities Issued to Unit Trust of India","106":"Special Securities Issued to National Bank for","108":"Special Drawing Rights at the I.M.F","109":"Income Tax Annuity Deposits","110":"Compulsory Deposits","111":"Deposits By State Bank of India","112":"Deposits by the Kudremukh Iron ore Company","113":"Deposits by the Indian Oil Corporation","114":"Deposits by the Madras Refineries Ltd.","115":"Deposits by the General Insurance Corporation","116":"Deposits by the Life Insurance Corporation of","117":"Deposits of Unit Trust of India","118":"Deposits of the I.B.R.D.","119":"National Deposit Scheme","120":"Special Securities Issued to Nationalised Banks","121":"Special Deposits by the Employees State","122":"Special Deposits by the Unit Trust","123":"Special Deposits of Employees Provident Fund","124":"Special Deposits of Employees Deposit Linked","125":"Petroleum Bonds","126":"Special Securities issued to Stressed Assets","127":"Special Securities issued to Food Corporation","128":"Special Securities issued to Oil Marketing","129":"Issue of Special Bonds to Fertilizers","130":"Remission of Duties and Taxes on Exported","131":"Rebate on State and Central Taxes and Levies","132":"Merchandise Export from India Scheme (MEIS)","133":"Service Exports from India Scheme (SEIS)","134":"Target Plus Scheme Scrips Deposit","135":"Other Scrips Deposit"}}
    }},
    "8013":{"name":"Other Deposits and Accounts","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Deposit Schemes for","minors":{"101":"Deposit Scheme for Retiring Government","102":"Deposit Scheme for Retiring Employees of"}},
        "60":{"name":"Other Deposits Schemes","minors":{"101":"Mahila Samriddhi Yojna for Rural Women"}}
    }},
    "8014":{"name":"Postal Life Insurance Schemes","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Postal Life Insurance","minors":{"101":"Net PLI Corpus as on 31st October, 2009","102":"PLI Whole Life Assurance Schemes","103":"PLI Convertible Whole Life Assurance","104":"PLI Endowment Assurance Schemes","105":"PLI Anticipated Endowment Assurance","106":"PLI Joint Endowment Assurance Schemes","107":"PLI Children Policy Schemes","108":"Loans to PLI Policy Holders"}},
        "02":{"name":"Rural Postal Life","minors":{"101":"Net RPLI Corpus as on 31st October, 2009","102":"RPLI Whole Life Assurance Schemes","103":"RPLI Convertible Whole Life Assurance","104":"RPLI Endowment Assurance Schemes","105":"RPLI Anticipated Endowment Assurance","106":"RPLI Gram Yojna","107":"RPLI Children Policy Schemes","108":"Loans to RPLI Policy Holders"}}
    }},
    "8015":{"name":"Investments of Post Office Insurance Fund","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Investments of net corpus","minors":{"101":"Investments of Net Postal Life Insurance (PLI)","102":"Investments of Net Rural Postal Life Insurance"}},
        "02":{"name":"Investments of net Postal","minors":{"101":"Investments made through ‘SBI Funds","102":"Investments made through ‘UTI Asset","103":"Investments in Fixed and Term Deposits","104":"Other Investments"}},
        "03":{"name":"Investments of net Rural","minors":{"101":"Investments made through ‘SBI Funds","102":"Investments made through ‘UTI Asset","103":"Investments in Fixed and Term Deposits","104":"Other Investments"}}
    }},
    "8016":{"name":"Income and Expenditure of Post Office Insurance Fund","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Incomes on Investments of","minors":{"101":"Interest Income on Balance PLI Funds/Corpus","102":"Interest Income on Investments of PLI Funds","103":"Interest Income on investments from net PLI","104":"Interest Income on Loans to the PLI policy","105":"Dividend Incomes on investments of PLI","106":"Price Differential (Profit) on sale/discharge/","107":"Price Differential (Losses) on sale /discharge/","108":"Receipts on account of Bonus Shares (Face"}},
        "02":{"name":"Incomes on Investments of","minors":{"101":"Interest Income on balance RPLI Funds/","102":"Interest Income on Investments of RPLI funds","103":"Interest Income on Investments from net RPLI","104":"Interest Income on Loans to the RPLI policy","105":"Dividend Incomes on investments of RPLI","106":"Price Differential (Profit) on sale/ discharge/","107":"Price Differential (Losses) on sale/ discharge/","108":"Receipts on account of Bonus Shares (Face"}},
        "03":{"name":"Other Incomes of Post","minors":{"101":"Other Incomes in respect of Postal Life","102":"Other Incomes in respect of Rural Postal Life"}},
        "04":{"name":"Establishment related","minors":{"101":"Postal Life Insurance Directorate","102":"Post Office Insurance Fund Investment","103":"Director of Postal Life Insurance, Kolkata","104":"Postal Life Insurance Branches in various","105":"Expenditure related to Rural Postal Life"}},
        "05":{"name":"Bonus Payments to the","minors":{"101":"Bonus Payments to the PLI Policy Holders","102":"Bonus Payments to the Rural PLI Policy"}},
        "06":{"name":"Management Costs","minors":{"101":"Promotion and Marketing","102":"Professional Services","103":"Payments of Remunerations to Portfolio/ Fund","104":"Payments of Remuneration to Department of","105":"Payments of charges to Custodian Banks","106":"Payments of brokerage/commission to Brokers,","107":"Payments of various Levies and Taxes, etc.","108":"Payment for IT Operations of PLI/RPLI"}},
        "07":{"name":"Evaluation of Post Office","minors":{"101":"Profit as a result of Evaluation of the assets of","102":"Loss as a result of Evaluation of the assets of","103":"Profit as a result of Evaluation of the assets of","104":"Loss as a result of Evaluation of the assets of"}}
    }},
    "8031":{"name":"Other Savings Deposits","sub_majors":{
        "00":{"name":"General","minors":{"102":"State Savings Bank Deposits"}}
    }},
    "8032":{"name":"Other Savings Certificates","sub_majors":{
        "00":{"name":"General","minors":{"102":"State Savings Certificates","103":"Treasury Savings Deposit Certificates","105":"Savings Certificate – Bank Series"}}
    }},
    "8115":{"name":"Depreciation Renewal Reserve Fund","sub_majors":{
        "00":{"name":"General","minors":{"101":"Depreciation Reserve Funds-Railways","102":"Depreciation Reserve Funds-Railways","103":"Depreciation Reserve Funds- Government","104":"Depreciation Reserve Funds- Government","105":"Depreciation Reserve Funds-Investment"}}
    }},
    "8116":{"name":"Revenue Reserve Funds","sub_majors":{
        "00":{"name":"General","minors":{"102":"Railway Revenue Reserve Fund-Investment","104":"Posts and Telegraphs Revenue Reserve Fund","105":"Telecommunication Revenue Reserve Fund"}}
    }},
    "8117":{"name":"Development Funds","sub_majors":{
        "00":{"name":"General","minors":{"101":"Railway Development Fund-Commercial Lines","102":"Railway Development Fund-Strategic"}}
    }},
    "8118":{"name":"Capital Reserve Funds","sub_majors":{
        "00":{"name":"General","minors":{"101":"Capital Reserve Fund-Posts and Telegraphs","105":"Telecommunication Capital Reserve Fund","106":"Railway Capital Fund"}}
    }},
    "8121":{"name":"General and Other Reserve Funds","sub_majors":{
        "00":{"name":"General","minors":{"101":"General and Other Reserve Funds of Govt.","102":"Development fund for Agricultural Purposes","103":"Railway Pension Fund-Commercial Lines","104":"Railway Pension Fund-Strategic Lines","107":"Staff Benefit Fund (Railway Commercial Lines)","108":"Staff Benefit Fund (Railways Strategic Lines)","109":"General Insurance Fund","110":"General Insurance Fund-Investment account","111":"Contingency Reserve Fund -Electricity (3)","112":"Contingency Reserve Fund -Electricity-","113":"Amenities Reserve Fund","114":"Amenities Reserve Fund-Investment Account","115":"Natural Calamities Unspent Marginal Money","116":"Natural Calamities Unspent Marginal Money","117":"Employees Welfare Fund (Andhra Pradesh","118":"National Fund for Control of Drug Abuse","120":"Swarna Jayanti Scholarship Reserve Fund","122":"State Disaster Response Fund","124":"Price Stabilization Fund","125":"Pharmaceutical Research and Development","126":"State Disaster Response Fund-Investment","127":"Senior Citizens’ Welfare Fund","128":"National Compensatory Afforestation Fund","129":"State Compensatory Afforestation Fund","130":"State Disaster Mitigation Fund"}}
    }},
    "8222":{"name":"Sinking Funds","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Appropriation for","minors":{"101":"Sinking Funds","102":"Other Appropriation"}},
        "02":{"name":"Sinking Fund Investment","minors":{"101":"Sinking Fund-Investment Account"}}
    }},
    "8223":{"name":"Famine Relief Fund","sub_majors":{
        "00":{"name":"General","minors":{"101":"Famine Relief Fund","102":"Famine Relief Fund-Investment Account"}}
    }},
    "8224":{"name":"Central Road and Infrastructure Fund","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "8225":{"name":"Roads and Bridges Fund","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"National Highways","minors":{"101":"National Highways Permanent Bridges Fees"}},
        "02":{"name":"State Roads and Bridges","minors":{"101":"Stale Road and Bridges Fund","102":"State Road and Bridges Fund-Investment"}},
        "03":{"name":"Monetization of National","minors":{"101":"Monetization of National Highways Fund"}}
    }},
    "8226":{"name":"Depreciation Renewal Reserve Fund","sub_majors":{
        "00":{"name":"General","minors":{"101":"Depreciation Reserve Funds of Government","102":"Depreciation Reserve Funds of Government"}}
    }},
    "8228":{"name":"Revenue Reserve Funds","sub_majors":{
        "00":{"name":"General","minors":{"101":"Revenue Reserve Funds","102":"Revenue Reserve Funds-Investment Account"}}
    }},
    "8229":{"name":"Development and Welfare Funds","sub_majors":{
        "00":{"name":"General","minors":{"101":"Development Funds For Educational","102":"Development Funds For Medical and Public","103":"Development Funds For Agricultural","104":"Development Funds For Animal Husbandry","105":"Sugar Development Fund","106":"Industrial Development Funds","107":"Funds for Development of Milk Supply","108":"Mining Areas Development Funds","109":"Cooperative Development Funds","110":"Electricity Development Funds","111":"Capital Construction Funds","112":"Port Development Funds","113":"Port Development Funds-Investment Account","114":"Mines Welfare Funds","115":"Cine- Workers Welfare Fund","116":"Kutch Benevolent Funds","117":"National Bio-Technological Core Fund","118":"National Science and Technology","119":"Employment Guarantee Fund","120":"Customs and Central Excise Welfare Fund","121":"Performance Award Fund","122":"Customs and Central Excise Special Fund for","123":"Consumer Welfare Fund","124":"National Fund for Control of Drug Abuse.","125":"Central Resource Pool for Development of","126":"Development Fund for Tea Sector","127":"Prarambhik Shiksha Kosh","128":"Indian Community Welfare Fund","129":"Madhyamik and Uchchatar Shiksha Kosh","130":"Pradhan Manti Swasthya Suraksha Nidhi","200":"Other Development and Welfare Fund"}}
    }},
    "8230":{"name":"Special Railway Safety Fund","sub_majors":{
        "00":{"name":"General","minors":{"101":"Special Railway Safety Fund (Commercial)","102":"Special Railway Safety Fund (Strategic)"}}
    }},
    "8231":{"name":"Railway Safety Fund","sub_majors":{
        "00":{"name":"General","minors":{"101":"Railway Safety Fund (Commercial)","102":"Railway Safety Fund (Strategic)"}}
    }},
    "8232":{"name":"Rural Employment Guarantee Funds","sub_majors":{
        "00":{"name":"General","minors":{"101":"National Rural Employment Guarantee Funds"}}
    }},
    "8235":{"name":"General and Other Reserve Funds","sub_majors":{
        "00":{"name":"General","minors":{"110":"Food Grains Reserve Fund","113":"National Renewal Funds","114":"State Renewal Fund","115":"Telecom Regulatory Authority of India","116":"Investor Education and Protection Fund","117":"Guarantee Redemption Fund","118":"Universal Service Obligation Fund","119":"National Calamity Contingency Fund","120":"Guarantee Redemption Fund – Investment","121":"MUTP loan repayment reserve fund","122":"Insurance Regulatory and Development","124":"Farmers’ Debt Relief Fund (FDRF)","125":"National Disaster Response Fund (NDRF)","126":"Central Electricity Regulatory Commission","127":"Warehousing Development and Regulatory","128":"National Social Security Fund for Unorganized","129":"National Clean Energy Fund","131":"Nirbhaya Fund","133":"Securities and Exchange Board of India","134":"Power System Development Fund","135":"Rastriya Swachhata Kosh","138":"Gold Reserve Fund-Sovereign Gold Bond","139":"Gold Reserve Fund-Gold Monetisation","141":"Krishi Kalyan Kosh","142":"Bharat Infrastructure Kosh","143":"Goods and Services Tax Compensation Fund","144":"National Mineral Exploration Trust Fund","145":"National Disaster Mitigation Fund","146":"Sovereign Green Fund","147":"Agriculture Infrastructure and Development","148":"Oil Industry Development Fund","149":"Unified Pension Scheme for Government","150":"Fund for Innovation and Technology (FIAT)","151":"State Mineral Exploration Trust Fund","153":"Technology in National Security Fund(TNS)","154":"Economic Stabilization Fund","155":"Health Security se National Security Cess Fund","200":"Other Funds","201":"Other Funds-Investment Account"}}
    }},
    "8336":{"name":"Civil Deposits","sub_majors":{
        "00":{"name":"General","minors":{"101":"Security Deposits","102":"National Compensatory Afforestation Deposits","103":"State Compensation Afforestation Deposits","800":"Other Deposits"}}
    }},
    "8337":{"name":"Deposits of Railways","sub_majors":{
        "00":{"name":"General","minors":{"101":"Indian Railway Deposits","102":"IRCA-Employees' Provident Fund","103":"Contributory IRCA-Employees' Provident","104":"Non Contributory IRCA-Employees' Provident"}}
    }},
    "8338":{"name":"Deposits of Local Funds","sub_majors":{
        "00":{"name":"General","minors":{"101":"Deposits of Municipal Corporations","102":"Deposits of State Transport Corporations","103":"Deposits of State Housing Boards","104":"Deposits of other Autonomous Bodies"}}
    }},
    "8342":{"name":"Other Deposits","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "8443":{"name":"Civil Deposits","sub_majors":{
        "00":{"name":"General","minors":{"101":"Revenue Deposits","102":"Customs and opium Deposits","103":"Security Deposits","104":"Civil Courts Deposits","105":"Criminal Courts Deposits","106":"Personal Deposits","107":"Trust Interest Funds","108":"Public works Deposits","109":"Forest Deposits","110":"Deposits of Police Funds","111":"Other Departmental Deposits","112":"Deposits for purchases etc. in India","113":"Deposits for purchases etc, abroad","114":"Export Trade Deposits","115":"Deposits received by Government Commercial","116":"Deposits under various Central and State","117":"Deposits for work done for Public bodies or","118":"Deposits of fees received by Government","119":"Companies Liquidation Accounts","120":"Deposits of Autonomous District and Regional","121":"Deposits in Connection with Elections","122":"Mines Labour Welfare Deposits","123":"Deposits of Educational Institutions","124":"Unclaimed Deposits in the G.P. Fund","125":"Unclaimed Savings Bank Deposits","126":"Unclaimed Deposits in other Provident","127":"Deposits of Local Bodies for meeting claims of","128":"Deposits on a/c of Government deposits","129":"Deposits on a/c of cost price of Liquor, Ganja","130":"Provident Societies Liquidation Account","800":"Other Deposits"}}
    }},
    "8444":{"name":"Defence Deposits","sub_majors":{
        "00":{"name":"General","minors":{"101":"Defence Services Deposits","102":"Unclaimed Provident Fund Deposits","800":"Other Deposits"}}
    }},
    "8445":{"name":"Railway Deposits","sub_majors":{
        "00":{"name":"General","minors":{"101":"Indian Railway Deposits","102":"Deposits of Branch Line Companies","103":"Unclaimed Provident Fund Deposits","104":"Trust Interest Account","800":"Other Deposits"}}
    }},
    "8446":{"name":"Postal Deposits","sub_majors":{
        "00":{"name":"General","minors":{"101":"Postal Deposits","102":"Other Postal Deposits","800":"Other Deposits"}}
    }},
    "8447":{"name":"Telecommunication Deposits","sub_majors":{
        "00":{"name":"General","minors":{"101":"Telecommunication Deposits","800":"Other Deposits"}}
    }},
    "8448":{"name":"Deposits of Local Funds","sub_majors":{
        "00":{"name":"General","minors":{"101":"District Funds","102":"Municipal Funds","103":"Cantonment Funds","104":"Funds of Insurance Association of India","105":"State Transport Corporation Funds","106":"Funds of the ICAR","107":"State Electricity Boards Working Funds","108":"State Housing Boards Funds","109":"Panchayat Bodies Funds","110":"Education Funds","111":"Medical and Charitable Funds","112":"Port and Marine Funds","113":"Ladakh Autonomous Hill Development","114":"Jharkhand Area Autonomous Council Fund","120":"Other Funds"}}
    }},
    "8449":{"name":"Other Deposits","sub_majors":{
        "00":{"name":"General","minors":{"101":"Countess of Dufferin Fund","102":"Cement Regulation Account","103":"Subventions from Central Road and","104":"Deposits of Mines Provident Fund","105":"Deposits of Market Loans","106":"Accounts under Indo-US Agreement 1974","107":"Deposits of Income tax, Super tax, Excess","108":"Deposits of Local Bodies for discharge of","109":"Levy Sugar Price Equalisation Fund","110":"Personal Injuries (Compensation and","111":"Drug Prices Equalisation Fund","112":"Coconut Development Fund","113":"Oil-seeds and Vegetable Oil Development","114":"Advance Deposits for IDA Aided Projects","115":"Advance Deposits for IBRD Aided Projects","117":"Advance Deposits for IFAD Aided Projects","118":"Advance Deposits for Japanese grants aided","119":"Advance Deposits for ADB assisted","120":"Miscellaneous Deposits","122":"Deposits for un-apportioned IGST","121":"National Permit Account","123":"National Mineral Exploration Trust Deposits","124":"Electronic Cash Ledger of Customs"}},
        "01":{"name":"Tax component of the un-apportioned IGST","minors":{"800":"Other Receipts or Expenditure"}},
        "02":{"name":"Interest component of the un-apportioned IGST","minors":{"800":"Other Receipts or Expenditure"}},
        "03":{"name":"Penalty component of the un-apportioned IGST","minors":{"800":"Other Receipts or Expenditure"}},
        "04":{"name":"Fees component of the un-apportioned IGST","minors":{"800":"Other Receipts or Expenditure"}},
        "05":{"name":"Others component of the un-apportioned IGST","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "8450":{"name":"Balance Account of Union Territories","sub_majors":{
        "00":{"name":"General","minors":{"101":"Balance of Puducherry","102":"Balance of Goa, Daman and Diu","104":"Balance of Arunachal Pradesh","105":"Balance of Mizoram.","106":"Balance of National Capital Territory of Delhi."}}
    }},
    "8451":{"name":"Bhopal Gas Leak Disaster Relief Fund","sub_majors":{
        "00":{"name":"General","minors":{"101":"Claims and Relief Fund","102":"Claims and Relief Fund -Investment Account","103":"Insurance Fund","104":"Insurance Fund - Investment Account","105":"Contingency Fund","106":"Contingency Fund - Investment Account.","107":"Advance to Union Government for payment of"}}
    }},
    "8452":{"name":"National Investment Fund","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Civil","minors":{"101":"Proceeds of disinvestment of Government","102":"Disinvestment Proceeds of Government of"}}
    }},
    "8453":{"name":"Income and Expenditure Account of National Investment Fund","sub_majors":{
        "00":{"name":"General","minors":{"101":"Amount meant for Expenditure on Social","102":"Amount meant for Capital investment in"}}
    }},
    "8454":{"name":"Funds under Treasury Single Account TSA System","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "8455":{"name":"Settlement Account with India Post Payment Bank IPPB","sub_majors":{
        "00":{"name":"General","minors":{"101":"Transactions with IPPB"}},
        "01":{"name":"Deposits (Receipt) from IPPB Customers","minors":{"800":"Other Receipts or Expenditure"}},
        "02":{"name":"Withdrawal (Payment) to IPPB Customers","minors":{"800":"Other Receipts or Expenditure"}},
        "03":{"name":"Settlement with IPPB for Net Deposits (Payments)","minors":{"800":"Other Receipts or Expenditure"}},
        "04":{"name":"Settlement with IPPB for Net Withdrawals (Receipts)","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "8550":{"name":"Civil Advances","sub_majors":{
        "00":{"name":"General","minors":{"101":"Forest Advances","102":"Revenue Advances","103":"Other Departmental Advances","104":"Other Advances"}}
    }},
    "8551":{"name":"Defence Advances","sub_majors":{
        "00":{"name":"General","minors":{"101":"Defence Advances"}}
    }},
    "8552":{"name":"Railway Advances","sub_majors":{
        "00":{"name":"General","minors":{"101":"Department Advances"}}
    }},
    "8553":{"name":"Postal Advances","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Postal Advances","minors":{"101":"Postal Advances"}},
        "02":{"name":"Special Post Office","minors":{"101":"Advance paid to SBI Funds Management","102":"Advance paid to SBI Funds Management","103":"Advance paid to UTI Asset Management","104":"Advance paid to UTI Asset Management"}}
    }},
    "8554":{"name":"Telecommunication Advances","sub_majors":{
        "00":{"name":"General","minors":{"101":"Telecommunication Advances"}}
    }},
    "8656":{"name":"Coinage Accounts","sub_majors":{
        "00":{"name":"General","minors":{"101":"Small Coins Depot Balances","102":"Rupee Coin Balances","103":"Quaternary Alloy Coin Balances","104":"Bronze and Copper Coinage Account","105":"Nickel Coinage Account","106":"Aluminum Coinage Account","107":"Silver Alloy Rupee Coinage Account","108":"Quaternary Alloy Coinage Account","109":"Ferritic Stainless Steel Coins Account."}}
    }},
    "8658":{"name":"Suspense Accounts","sub_majors":{
        "00":{"name":"General","minors":{"101":"Pay and Accounts Office-Suspense","102":"Suspense Account (Civil)","107":"Cash Settlement Suspense Account","108":"Public Sector Bank Suspense","109":"Reserve Bank Suspense-Headquarters","110":"Reserve Bank Suspense-Central Accounts","111":"Departmental adjusting account","112":"Tax Deducted at Source (TDS) Suspense","113":"Provident Fund Suspense","114":"External Assistance Suspense","115":"Suspense Account for purchases etc.","116":"Remittances between England and India","117":"Transactions on behalf of the Reserve","119":"Additional Wages Deposit Suspense","120":"Additional Dearness Allowance Deposit","121":"Additional Dearness Allowance Deposit","123":"A.I.S Officers' Group Insurance Scheme","124":"Payments on behalf of Central claims","126":"Broadcasting Receiver Licence Fee","127":"Investment Account of Madhya Bharat","129":"Material Purchase settlement suspense Account","134":"Cash Settlement between Accountant General,","135":"Cash Settlement between Accountant General,","136":"Customs Receipts awaiting transfer to the","138":"Other Nominated Banks (Private Sector Banks)","139":"GST-Tax Deducted at Source Suspense","140":"GST Refunds made by Centre on Behalf of"}}
    }},
    "8659":{"name":"Suspense Accounts Defence","sub_majors":{
        "00":{"name":"General","minors":{"101":"Pay and Accounts Office Suspense","102":"Accountant General Suspense","108":"Public Sector Bank Suspense","109":"Reserve Bank Suspense","113":"Provident Fund Suspense","125":"Adjustment in Debt Settlement with Pakistan","138":"Other Nominated Banks (Private Sector Banks)","140":"Miscellaneous Suspense"}}
    }},
    "8660":{"name":"Suspense Accounts Railways","sub_majors":{
        "00":{"name":"General","minors":{"101":"Pay and Accounts Office Suspense","102":"Accountant General Suspense","108":"Public Sector Bank Suspense","109":"Reserve Bank Suspense","117":"Transactions on behalf of the Reserve Bank","125":"Adjustment in Debt Settlement with Pakistan","132":"Transactions with Bangladesh","138":"Other Nominated Banks (Private Sector Banks)","140":"Miscellaneous Suspense"}}
    }},
    "8661":{"name":"Suspense Accounts Postal","sub_majors":{
        "00":{"name":"General","minors":{"101":"Pay and Accounts Office Suspense","102":"Accountant General Suspense","108":"Public Sector Bank Suspense","109":"Reserve Bank Suspense","113":"Provident Fund Suspense","128":"Postal Investments - cost of Government","137":"CAO Telecom Suspense","138":"Other Nominated Banks (Private Sector Banks)","140":"Miscellaneous Suspense"}}
    }},
    "8662":{"name":"Suspense Accounts Telecommunication","sub_majors":{
        "00":{"name":"General","minors":{"101":"Pay and Accounts Office Suspense","102":"Accountant General Suspense","103":"Railway Account Suspense","104":"Defence Accounts Suspense","108":"Public Sector Bank Suspense","109":"Reserve Bank Suspense","113":"Provident Fund Suspense","114":"Other Miscellaneous Suspense items","137":"Postal Account Suspense","138":"Other Nominated Banks (Private Sector Banks)","140":"Miscellaneous Suspense"}}
    }},
    "8663":{"name":"Accounting Adjustment Suspense","sub_majors":{
        "00":{"name":"General","minors":{"136":"Discount Sinking Fund","137":"Redemption of 12.08% Government of India"}}
    }},
    "8670":{"name":"Cheques and Bills","sub_majors":{
        "00":{"name":"General","minors":{"101":"Pre-audit cheques","102":"Pay and Accounts Offices cheques","103":"Departmental Cheques","104":"Treasury Cheques","105":"I.R.L.A. Cheques","106":"Telecommunication Accounts Office","107":"Postal Cheques","108":"Railway Cheques","109":"Defence Cheques","110":"Electronic Advices","111":"Pay and Accounts Offices Electronic Advices","112":"Pr./Controller of Communication Accounts","113":"Treasury Electronic Advices","114":"Departmental (CDDOs) Electronic Advices"}}
    }},
    "8671":{"name":"Departmental Balances","sub_majors":{
        "00":{"name":"General","minors":{"101":"Civil","102":"Posts","103":"Telecommunications","104":"Defence","105":"Railways"}}
    }},
    "8672":{"name":"Permanent Cash Imperest","sub_majors":{
        "00":{"name":"General","minors":{"101":"Civil","102":"Posts","103":"Telecommunications","104":"Defence","105":"Railways"}}
    }},
    "8673":{"name":"Cash Balance Investment Account","sub_majors":{
        "00":{"name":"General","minors":{"101":"Cash Balance Investment Account"}}
    }},
    "8674":{"name":"Security Deposits made by Government","sub_majors":{
        "00":{"name":"General","minors":{"101":"Security Deposits made by Government"}}
    }},
    "8675":{"name":"Deposits with Reserve Bank","sub_majors":{
        "00":{"name":"General","minors":{"101":"Central-Civil (1)","102":"Posts","103":"Telecommunications","104":"Defence (l)","105":"Railways","106":"States (l)","107":"Central-Civil-Market Stabilization Scheme","108":"Union Territory Governments"}}
    }},
    "8677":{"name":"Remittances into Banks and Treasuries","sub_majors":{
        "00":{"name":"General","minors":{"102":"Postal","103":"Railway","104":"Defence","105":"Telecommunication"}}
    }},
    "8679":{"name":"Accounts with Governments of other Countries","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "8680":{"name":"Miscellaneous Government Accounts","sub_majors":{
        "00":{"name":"General","minors":{"101":"Ledger Balance Adjustment Account","102":"Writes-off from Heads of Account closing to"}}
    }},
    "8781":{"name":"Money Orders","sub_majors":{
        "00":{"name":"General","minors":{"101":"Cash Remittances between Treasuries and","102":"Public Works Remittances (1)","103":"Forest Remittances","104":"Remittances of Govt. Commercial","105":"Reserve Bank of India Remittances","106":"Small Coin Depot Remittances","107":"Mint Remittances","108":"Other Departmental Remittances","109":"Assam and Meghalaya Remittances","110":"Miscellaneous Remittances","111":"Meghalaya & Manipur Remittances","112":"Nagaland & Manipur Remittances","113":"Tripura & Nagaland Remittances","114":"Nagaland and Arunachal Pradesh Remittances","115":"Assam & Nagaland Remittances","116":"Assam & Tripura Remittances","117":"Meghalaya & Tripura Remittances","118":"Pay and Accounts office Remittances","120":"Mines Labour Welfare Remittances","121":"Posts & Telegraphs Remittances","122":"Transfers within the same Railway","123":"Remittances of M.E.S Offices","124":"Transfers between M.E.S. Officers","125":"Himachal Pradesh Suspense","126":"Manipur Suspense","127":"Mizoram Suspense","128":"Arunachal Pradesh Suspense","129":"Transfer within Rajasthan Canal Projects","130":"Remittances between Ministry of External"}}
    }},
    "8782":{"name":"Cash Remittances and adjustments between officers rendering accounts to the same Accounts Officer","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "8783":{"name":"Agency arrangements of DoP with other Departments and Agencies","sub_majors":{
        "00":{"name":"General","minors":{"101":"Collection on Sale of Railway Tickets"}}
    }},
    "8785":{"name":"Other Remittances","sub_majors":{
        "00":{"name":"General","minors":{"101":"Foreign Remittances"}}
    }},
    "8786":{"name":"Adjusting Account between Central and State Governments","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "8787":{"name":"Adjusting Account with Railways","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "8788":{"name":"Adjusting Account with Posts","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "8789":{"name":"Adjusting Account with Defence","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "8793":{"name":"Inter State Suspense Account","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "8794":{"name":"Accounts with the High Commissioner for India in UK","sub_majors":{
        "00":{"name":"General","minors":{"101":"Items adjustable in India","102":"Items adjustable in England"}}
    }},
    "8795":{"name":"Adjusting Account with Telecommunications","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "8797":{"name":"Exchange Accounts","sub_majors":{
        "00":{"name":"General","minors":{"800":"Other Receipts or Expenditure"}},
        "01":{"name":"Accounts between Civil &","minors":{"800":"Other Receipts or Expenditure"}},
        "02":{"name":"Accounts between","minors":{"800":"Other Receipts or Expenditure"}},
        "03":{"name":"Accounts between","minors":{"800":"Other Receipts or Expenditure"}},
        "04":{"name":"Accounts between Postal A separate minor head for accounts between any two","minors":{"800":"Other Receipts or Expenditure"}},
        "05":{"name":"Accounts between","minors":{"800":"Other Receipts or Expenditure"}}
    }},
    "8999":{"name":"Cash Balance","sub_majors":{
        "00":{"name":"General","minors":{"101":"Cash in Treasuries","102":"Deposits with Reserve Bank","103":"Deposits in other Banks","104":"Remittances in Transit-Local","105":"Remittances in Transit-Foreign","106":"Market Stabilization Scheme"}}
    }},
}
# ─────────────────────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────────────────────
SCHEMA_COLS = ["Major_Code","Major_Name","Sub_Major_Code","Sub_Major_Name","Minor_Code","Minor_Name"]
LOCK_THRESHOLD = 800

def sanitize_text(v):
    if not isinstance(v,str): v=str(v)
    return re.sub(r"\s+"," ",v.strip())

def sanitize_code(v,digits):
    v=str(v).strip()
    return v.zfill(digits) if v.isdigit() else v

def sanitize_df(df):
    df=df.copy()
    for col,d in [("Major_Code",4),("Sub_Major_Code",2),("Minor_Code",3)]:
        if col in df.columns:
            df[col]=df[col].astype(str).apply(lambda x,dd=d:sanitize_code(x,dd))
    for col in ["Major_Name","Sub_Major_Name","Minor_Name"]:
        if col in df.columns:
            df[col]=df[col].astype(str).apply(sanitize_text)
    return df

def validate_row(row):
    errs=[]
    if not re.match(r"^\d{4}$",str(row.get("Major_Code",""))): errs.append("Major_Code must be 4 digits.")
    if not re.match(r"^\d{2}$",str(row.get("Sub_Major_Code",""))): errs.append("Sub_Major_Code must be 2 digits.")
    if not re.match(r"^\d{3}$",str(row.get("Minor_Code",""))): errs.append("Minor_Code must be 3 digits.")
    if not str(row.get("Major_Name","")).strip(): errs.append("Major_Name cannot be empty.")
    if not str(row.get("Minor_Name","")).strip(): errs.append("Minor_Name cannot be empty.")
    return errs

def build_master_df():
    rows=[]
    for mc,mv in MASTER_MAP.items():
        for smc,smv in mv["sub_majors"].items():
            for mnc,mnn in smv["minors"].items():
                rows.append((mc,mv["name"],smc,smv["name"],mnc,mnn))
    return sanitize_df(pd.DataFrame(rows,columns=SCHEMA_COLS))

def log_action(action,details):
    st.session_state["audit_log"].append({
        "Timestamp":datetime.datetime.now().strftime("%Y-%m-%d  %H:%M:%S"),
        "Action":action,"Details":details,
    })

def df_to_excel_bytes(df):
    buf=io.BytesIO()
    with pd.ExcelWriter(buf,engine="openpyxl") as w:
        df.to_excel(w,index=False,sheet_name="LMMHA")
        ws=w.sheets["LMMHA"]
        for col_cells in ws.columns:
            ml=max((len(str(c.value or "")) for c in col_cells),default=10)
            ws.column_dimensions[col_cells[0].column_letter].width=min(ml+4,60)
    return buf.getvalue()

def keyword_similarity(q,t,threshold=2):
    stop={"of","and","the","for","to","in","on","at","by","a","an","other","general","services","expenditure"}
    qw={w.lower() for w in re.split(r"\W+",q) if len(w)>2}-stop
    tw={w.lower() for w in re.split(r"\W+",t) if len(w)>2}-stop
    return len(qw&tw)>=threshold

def get_next_minor_code(df,major_code,sub_major_code):
    sub=df[(df["Major_Code"]==major_code)&(df["Sub_Major_Code"]==sub_major_code)]
    existing=set()
    for v in sub["Minor_Code"]:
        try: existing.add(int(v))
        except: pass
    c=101
    while c<LOCK_THRESHOLD:
        if c not in existing: return str(c).zfill(3),None
        c+=1
    return None,f"No slot in 101-799 for {major_code}/{sub_major_code}. Codes >=800 reserved."

def pad(v,d): return v.zfill(d) if str(v).isdigit() else str(v)

# ─────────────────────────────────────────────────────────────────────────────
# SESSION STATE
# ─────────────────────────────────────────────────────────────────────────────
if "ledger_df" not in st.session_state:
    st.session_state["ledger_df"]=build_master_df()
if "audit_log" not in st.session_state:
    st.session_state["audit_log"]=[]

# ─────────────────────────────────────────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="main-title">
  <h1>🏛️  Enterprise LMMHA Master Ledger &amp; Sanction Manager</h1>
  <p>Government of India &nbsp;·&nbsp; Controller General of Accounts &nbsp;·&nbsp;
     492 Major Heads &nbsp;·&nbsp; Correction Slip 1097 dated 31-03-2026</p>
</div>
""",unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 📋  Live Dashboard")
    df_live=st.session_state["ledger_df"]
    st.metric("Total Records",len(df_live))
    st.metric("Major Heads",df_live["Major_Code"].nunique())
    st.metric("Sub-Major Heads",df_live.groupby(["Major_Code","Sub_Major_Code"]).ngroups)
    st.metric("Minor Heads Mapped",len(df_live))
    st.markdown("---")
    st.markdown("### 📖  Code Format")
    st.markdown("""
- **Major** — 4 digits e.g. `2202`
- **Sub-Major** — 2 digits e.g. `02`
- **Minor** — 3 digits e.g. `109`
- Allocation range: **101 – 799**
- Codes **≥ 800** always reserved
- Format: `XXXX  XX  XXX`
""")
    st.markdown("---")
    if st.button("🔄  Reset to Full PDF Master Data",use_container_width=True):
        st.session_state["ledger_df"]=build_master_df()
        log_action("Reset","Ledger restored to all 492 heads from LMMHACS1097.")
        st.success("Reset — all 492 heads loaded.")
        st.rerun()

# ─────────────────────────────────────────────────────────────────────────────
# TABS
# ─────────────────────────────────────────────────────────────────────────────
tab1,tab2,tab3,tab4,tab5,tab6 = st.tabs([
    "🔍  Sanction Verifier",
    "📝  Code Allocator",
    "🔎  Search & Browse",
    "💾  File Ingestion",
    "📊  Ledger Explorer",
    "🕒  Audit Trail",
])

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 1 — SANCTION VERIFIER
# ═══════════════════════════════════════════════════════════════════════════════
with tab1:
    st.markdown("## 🔍  Sanction Code Verifier")
    st.markdown("""
**Primary tool for your father.** When an officer assigns a code like `2235 60 102`,
enter all three parts below to verify the full hierarchy exists in the official master.
Then enter the **new proposed code** to check if it is free or already taken.
""")
    st.markdown("""
<div class="info-box">
<b>Workflow:</b><br>
1️⃣ &nbsp;Enter <b>Major + Sub-Major + Existing Minor Code</b> — checks PDF master hierarchy<br>
2️⃣ &nbsp;If valid → enter <b>New Proposed Minor Code</b> — checks if free or occupied<br>
3️⃣ &nbsp;🟢 Green = Safe &nbsp;|&nbsp; 🟡 Yellow = Warning &nbsp;|&nbsp; 🔴 Red = Rejected
</div>
""", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### Step 1 — Enter the Existing Sanction Codes")
    st.markdown("Use **Dropdown** OR **Type directly** — text entry overrides dropdown.")

    col_dd, col_txt = st.columns(2)

    with col_dd:
        st.markdown("#### 📋  Dropdown Selection")
        mj_v_opts = ["— Select Major Head —"] + sorted(
            [f"{k}  |  {v['name']}" for k,v in MASTER_MAP.items()])
        mj_v_sel = st.selectbox("Major Head", mj_v_opts, key="v_mj_dd")
        dd_major = mj_v_sel.split("  |  ")[0].strip() if "  |  " in mj_v_sel else ""

        if dd_major and dd_major in MASTER_MAP:
            sm_v_opts = ["— Select Sub-Major —"] + sorted(
                [f"{k}  |  {v['name']}" for k,v in MASTER_MAP[dd_major]["sub_majors"].items()])
        else:
            sm_v_opts = ["— Select Major first —"]
        sm_v_sel = st.selectbox("Sub-Major Head", sm_v_opts, key="v_sm_dd")
        dd_sub = sm_v_sel.split("  |  ")[0].strip() if "  |  " in sm_v_sel else ""

        if dd_major and dd_sub and dd_major in MASTER_MAP and \
           dd_sub in MASTER_MAP.get(dd_major,{}).get("sub_majors",{}):
            mn_v_opts = ["— Select Minor Code —"] + sorted(
                [f"{k}  |  {v}" for k,v in
                 MASTER_MAP[dd_major]["sub_majors"][dd_sub]["minors"].items()])
        else:
            mn_v_opts = ["— Select Sub-Major first —"]
        mn_v_sel = st.selectbox("Minor Head", mn_v_opts, key="v_mn_dd")
        dd_minor = mn_v_sel.split("  |  ")[0].strip() if "  |  " in mn_v_sel else ""

    with col_txt:
        st.markdown("#### ⌨️  Type Manually")
        st.markdown(" ")
        txt_major = st.text_input("Major Code (4 digits)", placeholder="e.g. 2235",
                                   max_chars=4, key="v_mj_txt").strip()
        txt_sub   = st.text_input("Sub-Major Code (2 digits)", placeholder="e.g. 60",
                                   max_chars=2, key="v_sm_txt").strip()
        txt_minor = st.text_input("Existing Minor Code (3 digits)", placeholder="e.g. 102",
                                   max_chars=3, key="v_mn_txt").strip()
        st.markdown('<div class="info-box" style="font-size:0.9rem">'
                    '<b>Tip:</b> Text input overrides dropdown when filled.</div>',
                    unsafe_allow_html=True)

    verify_major = pad(txt_major,4) if txt_major else (pad(dd_major,4) if dd_major else "")
    verify_sub   = pad(txt_sub,  2) if txt_sub   else (pad(dd_sub,  2) if dd_sub   else "")
    verify_minor = pad(txt_minor,3) if txt_minor else (pad(dd_minor,3) if dd_minor else "")

    st.markdown("---")

    if verify_major or verify_sub or verify_minor:
        st.markdown("### 📊  Real-Time Hierarchy Validation")

        major_valid = verify_major in MASTER_MAP
        sub_valid   = (major_valid and bool(verify_sub) and
                       verify_sub in MASTER_MAP.get(verify_major,{}).get("sub_majors",{}))
        minor_valid = (sub_valid and bool(verify_minor) and
                       verify_minor in MASTER_MAP.get(verify_major,{})
                       .get("sub_majors",{}).get(verify_sub,{}).get("minors",{}))

        c1,c2,c3 = st.columns(3)

        with c1:
            if not verify_major:
                st.markdown('<div class="info-box">⏳ <b>Major Head</b><br>Not entered</div>',
                            unsafe_allow_html=True)
            elif major_valid:
                mname = MASTER_MAP[verify_major]["name"]
                st.markdown(f'<div class="ok-box">✅ <b>Major — VALID</b><br>'
                            f'<b>{verify_major}</b><br>{mname[:60]}</div>',
                            unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="err-box">❌ <b>Major — INVALID</b><br>'
                            f'<b>{verify_major}</b> not found in LMMHA master</div>',
                            unsafe_allow_html=True)

        with c2:
            if not verify_sub:
                st.markdown('<div class="info-box">⏳ <b>Sub-Major</b><br>Not entered</div>',
                            unsafe_allow_html=True)
            elif not major_valid:
                st.markdown('<div class="warn-box">⚠️ <b>Sub-Major</b><br>'
                            'Fix Major Head first</div>', unsafe_allow_html=True)
            elif sub_valid:
                smname = MASTER_MAP[verify_major]["sub_majors"][verify_sub]["name"]
                st.markdown(f'<div class="ok-box">✅ <b>Sub-Major — VALID</b><br>'
                            f'<b>{verify_sub}</b><br>{smname[:60]}</div>',
                            unsafe_allow_html=True)
            else:
                vsubs = ", ".join(sorted(
                    MASTER_MAP.get(verify_major,{}).get("sub_majors",{}).keys()))
                st.markdown(f'<div class="err-box">❌ <b>Sub-Major — INVALID</b><br>'
                            f'<b>{verify_sub}</b> not mapped under {verify_major}<br>'
                            f'<small>Valid codes: {vsubs}</small></div>',
                            unsafe_allow_html=True)

        with c3:
            if not verify_minor:
                st.markdown('<div class="info-box">⏳ <b>Minor Head</b><br>Not entered</div>',
                            unsafe_allow_html=True)
            elif not sub_valid:
                st.markdown('<div class="warn-box">⚠️ <b>Minor Head</b><br>'
                            'Fix Sub-Major first</div>', unsafe_allow_html=True)
            elif minor_valid:
                mnname = MASTER_MAP[verify_major]["sub_majors"][verify_sub]["minors"][verify_minor]
                st.markdown(f'<div class="ok-box">✅ <b>Minor — VALID</b><br>'
                            f'<b>{verify_minor}</b><br>{mnname[:60]}</div>',
                            unsafe_allow_html=True)
            else:
                vmns = ", ".join(sorted(
                    MASTER_MAP.get(verify_major,{}).get("sub_majors",{})
                    .get(verify_sub,{}).get("minors",{}).keys()))
                short = vmns[:160] + ("..." if len(vmns)>160 else "")
                st.markdown(f'<div class="err-box">❌ <b>Minor — INVALID</b><br>'
                            f'<b>{verify_minor}</b> not mapped under {verify_major}→{verify_sub}<br>'
                            f'<small>Valid codes: {short}</small></div>',
                            unsafe_allow_html=True)

        st.markdown("---")

        if verify_major and verify_sub and verify_minor:
            if minor_valid:
                mname  = MASTER_MAP[verify_major]["name"]
                smname = MASTER_MAP[verify_major]["sub_majors"][verify_sub]["name"]
                mnname = MASTER_MAP[verify_major]["sub_majors"][verify_sub]["minors"][verify_minor]
                st.success(
                    f"✅  **HIERARCHY VALID** — "
                    f"`{verify_major} → {verify_sub} → {verify_minor}` "
                    f"exists in official LMMHA master.")
                st.markdown(f"""
<div class="ok-box" style="font-size:1.05rem">
<b>✅ Verified Hierarchy:</b><br>
&nbsp;&nbsp;Major Head &nbsp;&nbsp;&nbsp;: <b>{verify_major}</b> — {mname}<br>
&nbsp;&nbsp;Sub-Major Head : <b>{verify_sub}</b> — {smname}<br>
&nbsp;&nbsp;Minor Head &nbsp;&nbsp;&nbsp;: <b>{verify_minor}</b> — {mnname}
</div>""", unsafe_allow_html=True)
                log_action("Sanction Verified",
                           f"Valid: {verify_major}/{verify_sub}/{verify_minor} — {mnname}")

                st.markdown("---")
                st.markdown("### Step 2 — Check New Proposed Minor Code")
                st.markdown("Enter the **new 3-digit code** proposed by the officer.")

                nc1, nc2 = st.columns(2)
                all_block = MASTER_MAP[verify_major]["sub_majors"][verify_sub]["minors"]

                with nc1:
                    st.markdown("#### 📋  Select from existing codes")
                    nm_dd_opts = ["— Select to check —"] + sorted(
                        [f"{k}  |  {v}" for k,v in all_block.items()])
                    nm_dd_sel = st.selectbox("Pick code to check", nm_dd_opts, key="v_nm_dd")
                    dd_new = nm_dd_sel.split("  |  ")[0].strip() if "  |  " in nm_dd_sel else ""

                with nc2:
                    st.markdown("#### ⌨️  Type a new code")
                    txt_new = st.text_input(
                        "New proposed Minor Code (3 digits)",
                        placeholder="e.g. 004 or 114",
                        max_chars=3, key="v_nm_txt").strip()

                new_minor = pad(txt_new,3) if txt_new else (pad(dd_new,3) if dd_new else "")

                if new_minor:
                    st.markdown("---")
                    try:
                        nmval = int(new_minor)
                    except:
                        nmval = 0

                    if nmval >= LOCK_THRESHOLD:
                        st.markdown(
                            f'<div class="err-box">🚫 <b>RESERVED — BLOCKED</b><br>'
                            f'Code <b>{new_minor}</b> is in reserved range (≥800).<br>'
                            f'800 = Other Expenditure | 900-series = Deduct-Receipts<br>'
                            f'<b>Cannot be allocated under any circumstances.</b></div>',
                            unsafe_allow_html=True)
                        log_action("Reserved Blocked",
                                   f"Attempted {new_minor} under {verify_major}/{verify_sub}")

                    elif new_minor in all_block:
                        ename = all_block[new_minor]
                        st.markdown(
                            f'<div class="err-box">🚫 <b>ALREADY EXISTS — REJECTED</b><br>'
                            f'Code <b>{new_minor}</b> is already mapped as:<br>'
                            f'&nbsp;&nbsp;<b>"{ename}"</b><br>'
                            f'under <b>{verify_major} → {verify_sub}</b><br><br>'
                            f'Your father should <b>NOT proceed</b>. '
                            f'Sanction must be returned for correction.</div>',
                            unsafe_allow_html=True)
                        log_action("Code Conflict",
                                   f"{new_minor} exists as '{ename}' under "
                                   f"{verify_major}/{verify_sub}")
                    else:
                        df_chk = st.session_state["ledger_df"]
                        in_sess = not df_chk[
                            (df_chk["Major_Code"]==verify_major) &
                            (df_chk["Sub_Major_Code"]==verify_sub) &
                            (df_chk["Minor_Code"]==new_minor)
                        ].empty

                        if in_sess:
                            sr = df_chk[
                                (df_chk["Major_Code"]==verify_major) &
                                (df_chk["Sub_Major_Code"]==verify_sub) &
                                (df_chk["Minor_Code"]==new_minor)
                            ].iloc[0]
                            st.markdown(
                                f'<div class="warn-box">⚠️ <b>EXISTS IN SESSION LEDGER</b><br>'
                                f'Code <b>{new_minor}</b> was allocated this session as:<br>'
                                f'&nbsp;&nbsp;<b>"{sr["Minor_Name"]}"</b><br>'
                                f'Verify before proceeding.</div>',
                                unsafe_allow_html=True)
                        else:
                            st.markdown(
                                f'<div class="ok-box">✅ <b>CODE IS FREE — SAFE TO ALLOCATE</b><br>'
                                f'Code <b>{new_minor}</b> is NOT currently mapped under<br>'
                                f'<b>{verify_major} → {verify_sub}</b><br><br>'
                                f'Your father can <b>proceed safely</b> with this allocation.</div>',
                                unsafe_allow_html=True)
                            log_action("New Code FREE",
                                       f"{new_minor} is free under {verify_major}/{verify_sub}")
            else:
                if not major_valid:
                    st.error(
                        f"🚫  **REJECTED** — Major Code `{verify_major}` does not exist "
                        f"in the official LMMHA master list.")
                elif not sub_valid:
                    st.error(
                        f"🚫  **REJECTED** — Sub-Major `{verify_sub}` is NOT mapped "
                        f"under Major `{verify_major}`. Mapping not feasible.")
                else:
                    st.error(
                        f"🚫  **REJECTED** — Minor Code `{verify_minor}` is NOT mapped "
                        f"under `{verify_major} → {verify_sub}`.")
                    st.markdown(
                        '<div class="err-box">⛔ Your father should <b>NOT proceed</b>. '
                        'Hierarchy is invalid per LMMHACS1097 dated 31-03-2026. '
                        'Return sanction to officer for correction.</div>',
                        unsafe_allow_html=True)
                log_action("Sanction REJECTED",
                           f"Invalid: {verify_major}/{verify_sub}/{verify_minor}")
    else:
        st.markdown(
            '<div class="info-box">👆 Enter Major, Sub-Major and Minor codes above '
            'to begin verification.</div>', unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 2 — CODE ALLOCATOR
# ═══════════════════════════════════════════════════════════════════════════════
with tab2:
    st.markdown("## 📝  Smart Code Allocator")
    st.markdown("Select Major + Sub-Major, enter description, auto-assign next sequential Minor Head.")
    df = st.session_state["ledger_df"]
    alloc_mode = st.radio("Input Method:", ["📋 Dropdown","⌨️ Type Manually"],
                           horizontal=True, key="t2_mode")
    c1,c2 = st.columns(2)
    alloc_mj = alloc_mjname = alloc_sm = alloc_smname = ""

    with c1:
        st.markdown("### ① Major Head")
        if alloc_mode == "📋 Dropdown":
            mj_o2 = sorted([f"{k}  |  {v['name']}" for k,v in MASTER_MAP.items()])
            mj_s2 = st.selectbox("Major Head", mj_o2, key="t2_mj_dd")
            alloc_mj     = mj_s2.split("  |  ")[0].strip()
            alloc_mjname = MASTER_MAP[alloc_mj]["name"]
        else:
            raw_mj = st.text_input("Major Code (4 digits)", placeholder="e.g. 4076",
                                    max_chars=4, key="t2_mj_txt").strip()
            alloc_mj     = raw_mj.zfill(4) if raw_mj.isdigit() else raw_mj
            alloc_mjname = MASTER_MAP.get(alloc_mj,{}).get("name","")
            if alloc_mj and alloc_mj not in MASTER_MAP:
                st.markdown(f'<div class="err-box">❌ {alloc_mj} not in LMMHA master</div>',
                            unsafe_allow_html=True)
            elif alloc_mjname:
                st.markdown(f'<div class="ok-box">✅ {alloc_mj} — {alloc_mjname[:55]}</div>',
                            unsafe_allow_html=True)

    with c2:
        st.markdown("### ② Sub-Major Head")
        if alloc_mode == "📋 Dropdown":
            if alloc_mj in MASTER_MAP:
                sm_o2 = sorted([f"{k}  |  {v['name']}"
                                 for k,v in MASTER_MAP[alloc_mj]["sub_majors"].items()])
                sm_s2 = st.selectbox("Sub-Major", sm_o2, key="t2_sm_dd")
                alloc_sm     = sm_s2.split("  |  ")[0].strip()
                alloc_smname = MASTER_MAP[alloc_mj]["sub_majors"][alloc_sm]["name"]
            else:
                st.warning("Select a valid Major Head first.")
        else:
            raw_sm = st.text_input("Sub-Major Code (2 digits)", placeholder="e.g. 01",
                                    max_chars=2, key="t2_sm_txt").strip()
            alloc_sm     = raw_sm.zfill(2) if raw_sm.isdigit() else raw_sm
            alloc_smname = MASTER_MAP.get(alloc_mj,{}).get("sub_majors",{}).get(alloc_sm,{}).get("name","")
            if alloc_sm and alloc_mj in MASTER_MAP and \
               alloc_sm not in MASTER_MAP[alloc_mj]["sub_majors"]:
                vsubs = ", ".join(sorted(MASTER_MAP[alloc_mj]["sub_majors"].keys()))
                st.markdown(f'<div class="err-box">❌ {alloc_sm} not under {alloc_mj}<br>'
                            f'<small>Valid: {vsubs}</small></div>', unsafe_allow_html=True)
            elif alloc_smname:
                st.markdown(f'<div class="ok-box">✅ {alloc_sm} — {alloc_smname[:55]}</div>',
                            unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### ③ New Sanction Description")
    new_desc = st.text_area("Official name for new Minor Head:",
                             placeholder="e.g. Drone Systems Procurement",
                             height=80, key="t2_desc")

    if st.button("⚡  Generate Official Structure", type="primary", key="t2_gen"):
        if not new_desc.strip():
            st.error("Please enter a description.")
        elif alloc_mj not in MASTER_MAP:
            st.error(f"Major Code {alloc_mj} not in LMMHA master.")
        elif alloc_sm not in MASTER_MAP.get(alloc_mj,{}).get("sub_majors",{}):
            st.error(f"Sub-Major {alloc_sm} not mapped under Major {alloc_mj}.")
        else:
            desc_clean = sanitize_text(new_desc)
            exist_names = df[
                (df["Major_Code"]==alloc_mj) & (df["Sub_Major_Code"]==alloc_sm)
            ]["Minor_Name"].str.lower().tolist()

            if desc_clean.lower() in exist_names:
                st.error(f"🚫 Duplicate — '{desc_clean}' already exists under {alloc_mj}/{alloc_sm}.")
                log_action("Duplicate Blocked", f"'{desc_clean}' under {alloc_mj}/{alloc_sm}")
            else:
                sim = [n for n in exist_names if keyword_similarity(desc_clean,n,2)]
                if sim:
                    st.warning("⚠️ Similar entries: " +
                               ", ".join(f"`{h.title()}`" for h in sim[:4]) +
                               ". Proceeding.")
                next_code,err = get_next_minor_code(df,alloc_mj,alloc_sm)
                if err:
                    st.error(err)
                    log_action("Allocation Failed", err)
                else:
                    new_row = {
                        "Major_Code":alloc_mj,"Major_Name":alloc_mjname,
                        "Sub_Major_Code":alloc_sm,"Sub_Major_Name":alloc_smname,
                        "Minor_Code":next_code,"Minor_Name":desc_clean,
                    }
                    errs = validate_row(new_row)
                    if errs:
                        for e in errs: st.error(f"Validation: {e}")
                    else:
                        st.session_state["ledger_df"] = pd.concat(
                            [st.session_state["ledger_df"],pd.DataFrame([new_row])],
                            ignore_index=True)
                        now = datetime.datetime.now().strftime("%d %B %Y, %H:%M:%S")
                        log_action("Code Allocated",
                                   f"Assigned {next_code} to '{desc_clean}' under {alloc_mj}/{alloc_sm}")
                        mj_d  = alloc_mjname[:50]
                        sm_d  = alloc_smname[:50]
                        mn_d  = desc_clean[:50]
                        block = (
                            "╔══════════════════════════════════════════════════════════════╗\n"
                            "║   OFFICIAL GOVERNMENT MINOR HEAD ALLOCATION NOTICE           ║\n"
                            "╠══════════════════════════════════════════════════════════════╣\n"
                           f"║  Generated : {now:<49}║\n"
                            "╠══════════════════════════════════════════════════════════════╣\n"
                           f"║  MAJOR HEAD   : {alloc_mj} — {mj_d:<46}║\n"
                           f"║  SUB-MAJOR    : {alloc_sm} — {sm_d:<48}║\n"
                           f"║  MINOR (NEW)  : {next_code} — {mn_d:<48}║\n"
                           f"║  FULL KEY     : {alloc_mj} — {alloc_sm} — {next_code:<40}║\n"
                            "║  STATUS       : ✅ ALLOCATED & LOGGED IN SESSION LEDGER      ║\n"
                            "╚══════════════════════════════════════════════════════════════╝"
                        )
                        st.success(f"✅ Code **{next_code}** allocated to **'{desc_clean}'**")
                        st.markdown(f'<div class="result-block">{block}</div>',
                                    unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### Current Codes Under Selected Combination")
    df_cur = st.session_state["ledger_df"]
    if alloc_mj and alloc_sm:
        prev = df_cur[
            (df_cur["Major_Code"]==alloc_mj) &
            (df_cur["Sub_Major_Code"]==alloc_sm)
        ][["Minor_Code","Minor_Name"]].sort_values("Minor_Code").reset_index(drop=True)
        if prev.empty:
            st.info("No entries yet under this combination.")
        else:
            st.dataframe(prev, use_container_width=True, height=280)

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 3 — SEARCH & BROWSE
# ═══════════════════════════════════════════════════════════════════════════════
with tab3:
    st.markdown("## 🔎  Search & Browse Master Ledger")
    st.markdown("Dropdown AND text filters side by side — use either or both together.")
    df = st.session_state["ledger_df"]
    df_f = df.copy()

    fa1,fa2,fa3 = st.columns(3)
    with fa1:
        st.markdown("**Major Head**")
        mj_so = ["— All —"] + sorted((df["Major_Code"]+"  |  "+df["Major_Name"]).unique().tolist())
        mj_sd = st.selectbox("Major DD", mj_so, key="t3_mj_dd", label_visibility="collapsed")
        mj_st = st.text_input("or type Major Code", placeholder="2202",
                               max_chars=4, key="t3_mj_txt").strip()
        if mj_st.isdigit(): mj_st = mj_st.zfill(4)
        if mj_st:
            df_f = df_f[df_f["Major_Code"]==mj_st]
        elif mj_sd != "— All —":
            df_f = df_f[df_f["Major_Code"]==mj_sd.split("  |  ")[0].strip()]

    with fa2:
        st.markdown("**Sub-Major Head**")
        sm_raw = df_f[["Sub_Major_Code","Sub_Major_Name"]].drop_duplicates()
        sm_so  = ["— All —"] + sorted(
            (sm_raw["Sub_Major_Code"]+"  |  "+sm_raw["Sub_Major_Name"]).tolist())
        sm_sd  = st.selectbox("Sub DD", sm_so, key="t3_sm_dd", label_visibility="collapsed")
        sm_st  = st.text_input("or type Sub-Major Code", placeholder="02",
                                max_chars=2, key="t3_sm_txt").strip()
        if sm_st.isdigit(): sm_st = sm_st.zfill(2)
        if sm_st:
            df_f = df_f[df_f["Sub_Major_Code"]==sm_st]
        elif sm_sd != "— All —":
            df_f = df_f[df_f["Sub_Major_Code"]==sm_sd.split("  |  ")[0].strip()]

    with fa3:
        st.markdown("**Minor Head**")
        mn_raw = df_f[["Minor_Code","Minor_Name"]].drop_duplicates()
        mn_so  = ["— All —"] + sorted(
            (mn_raw["Minor_Code"]+"  |  "+mn_raw["Minor_Name"]).tolist())
        mn_sd  = st.selectbox("Minor DD", mn_so, key="t3_mn_dd", label_visibility="collapsed")
        mn_st  = st.text_input("or type Minor Code", placeholder="109",
                                max_chars=3, key="t3_mn_txt").strip()
        if mn_st.isdigit(): mn_st = mn_st.zfill(3)
        if mn_st:
            df_f = df_f[df_f["Minor_Code"]==mn_st]
        elif mn_sd != "— All —":
            df_f = df_f[df_f["Minor_Code"]==mn_sd.split("  |  ")[0].strip()]

    st.markdown("---")
    kw = st.text_input("🔍  Global Keyword Search (searches all name fields):",
                        placeholder="e.g. Hospital, Salary, Drone, Election ...",
                        key="t3_kw")
    sim_w = []
    if kw.strip():
        mask = (
            df_f["Major_Name"].str.contains(kw,case=False,na=False) |
            df_f["Sub_Major_Name"].str.contains(kw,case=False,na=False) |
            df_f["Minor_Name"].str.contains(kw,case=False,na=False)
        )
        df_f = df_f[mask]
        for _,row in df.iterrows():
            for fld in ["Major_Name","Sub_Major_Name","Minor_Name"]:
                if keyword_similarity(kw,str(row[fld]),2):
                    sim_w.append(
                        f"'{row['Minor_Name']}' under "
                        f"{row['Major_Code']}→{row['Sub_Major_Code']}→{row['Minor_Code']}")
        sim_w = list(dict.fromkeys(sim_w))[:8]
        log_action("Search",f"Keyword '{kw}'. {len(df_f)} results.")

    if sim_w:
        wt = "\n".join(f"• {w}" for w in sim_w)
        st.warning(f"⚠️  **Similarity Alert** — '{kw}' contextually matches:\n\n{wt}")

    st.markdown(f"### 📋  Results — **{len(df_f):,}** record(s)")
    if df_f.empty:
        st.info("No records match the current filters.")
    else:
        st.dataframe(df_f.reset_index(drop=True), use_container_width=True, height=420)
        m1,m2,m3 = st.columns(3)
        m1.metric("Filtered Records", len(df_f))
        m2.metric("Unique Minor Codes", df_f["Minor_Code"].nunique())
        m3.metric("Unique Major Heads", df_f["Major_Code"].nunique())

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 4 — FILE INGESTION
# ═══════════════════════════════════════════════════════════════════════════════
with tab4:
    st.markdown("## 💾  File Ingestion")
    st.markdown("""
<div class="info-box">
<b>Accepted:</b> CSV, Excel (.xlsx/.xls), JSON, PDF (digital text), Word (.docx)<br>
All processing done <b>entirely in memory</b> — nothing written to disk.<br>
<b>Required columns:</b> Major_Code, Major_Name, Sub_Major_Code, Sub_Major_Name, Minor_Code, Minor_Name
</div>
""", unsafe_allow_html=True)

    uploaded = st.file_uploader("Select file:",
                                 type=["csv","xlsx","xls","json","pdf","docx"],
                                 key="t4_up")
    if uploaded:
        raw      = uploaded.read()
        fname    = uploaded.name.lower()
        parsed_df = None
        perr      = None

        st.markdown(f'<div class="info-box">📂 File: <b>{uploaded.name}</b> '
                    f'({len(raw)/1024:.1f} KB)</div>', unsafe_allow_html=True)
        try:
            if fname.endswith(".csv"):
                parsed_df = pd.read_csv(io.BytesIO(raw), dtype=str)
                parsed_df.columns = [c.strip() for c in parsed_df.columns]
            elif fname.endswith((".xlsx",".xls")):
                parsed_df = pd.read_excel(io.BytesIO(raw), dtype=str)
                parsed_df.columns = [c.strip() for c in parsed_df.columns]
            elif fname.endswith(".json"):
                obj = json.loads(raw.decode("utf-8"))
                parsed_df = pd.DataFrame(obj if isinstance(obj,list) else [obj], dtype=str)
            elif fname.endswith(".pdf"):
                try:
                    import pypdf
                    reader = pypdf.PdfReader(io.BytesIO(raw))
                    rows = []
                    for page in reader.pages:
                        txt = page.extract_text() or ""
                        if not txt.strip(): continue
                        for line in txt.splitlines():
                            m = re.match(
                                r"(\d{4})\s+(.+?)\s+(\d{2})\s+(.+?)\s+(\d{3})\s+(.+)",
                                line.strip())
                            if m:
                                rows.append({
                                    "Major_Code":m.group(1),"Major_Name":m.group(2),
                                    "Sub_Major_Code":m.group(3),"Sub_Major_Name":m.group(4),
                                    "Minor_Code":m.group(5),"Minor_Name":m.group(6),
                                })
                    if not rows: raise ValueError("NO_TEXT")
                    parsed_df = pd.DataFrame(rows, dtype=str)
                except ImportError:
                    raise ImportError("pypdf not installed. Run: pip install pypdf")
            elif fname.endswith(".docx"):
                try:
                    import docx
                    doc  = docx.Document(io.BytesIO(raw))
                    rows = []
                    for tbl in doc.tables:
                        hdrs = [c.text.strip() for c in tbl.rows[0].cells]
                        cmap = {}
                        for i,h in enumerate(hdrs):
                            n = h.lower().replace(" ","_")
                            if "major_code" in n:     cmap["Major_Code"]    = i
                            elif "major_name" in n:   cmap["Major_Name"]    = i
                            elif "sub_major_code" in n: cmap["Sub_Major_Code"] = i
                            elif "sub_major_name" in n: cmap["Sub_Major_Name"] = i
                            elif "minor_code" in n:   cmap["Minor_Code"]   = i
                            elif "minor_name" in n:   cmap["Minor_Name"]   = i
                        if len(cmap)==6:
                            for row in tbl.rows[1:]:
                                cells = [c.text.strip() for c in row.cells]
                                rows.append({k:cells[v] for k,v in cmap.items()})
                    if not rows:
                        for para in doc.paragraphs:
                            m = re.match(
                                r"(\d{4})\s+(.+?)\s+(\d{2})\s+(.+?)\s+(\d{3})\s+(.+)",
                                para.text.strip())
                            if m:
                                rows.append({
                                    "Major_Code":m.group(1),"Major_Name":m.group(2),
                                    "Sub_Major_Code":m.group(3),"Sub_Major_Name":m.group(4),
                                    "Minor_Code":m.group(5),"Minor_Name":m.group(6),
                                })
                    if not rows: raise ValueError("No parseable data found in DOCX.")
                    parsed_df = pd.DataFrame(rows, dtype=str)
                except ImportError:
                    raise ImportError("python-docx not installed.")
        except Exception as exc:
            es = str(exc)
            if "NO_TEXT" in es or "image" in es.lower():
                perr = ("🖼️ **Scanned PDF** — no digital text found. "
                        "Please use OCR software first then re-upload.")
            else:
                perr = f"Parse error: {es}"

        if perr:
            st.error(perr)
        elif parsed_df is not None:
            rm = {}
            for col in parsed_df.columns:
                n = col.strip().lower().replace(" ","_").replace("-","_")
                if "major_code" in n:      rm[col]="Major_Code"
                elif "major_name" in n:    rm[col]="Major_Name"
                elif "sub_major_code" in n: rm[col]="Sub_Major_Code"
                elif "sub_major_name" in n: rm[col]="Sub_Major_Name"
                elif "minor_code" in n:    rm[col]="Minor_Code"
                elif "minor_name" in n:    rm[col]="Minor_Name"
            if rm: parsed_df = parsed_df.rename(columns=rm)
            for c in SCHEMA_COLS:
                if c not in parsed_df.columns: parsed_df[c]=""
            parsed_df = sanitize_df(parsed_df[SCHEMA_COLS])
            vidx = [i for i,r in parsed_df.iterrows() if len(validate_row(r.to_dict()))==0]
            inv  = len(parsed_df)-len(vidx)
            if inv: st.warning(f"⚠️ {inv} invalid row(s) skipped.")
            parsed_df = parsed_df.loc[vidx]
            if parsed_df.empty:
                st.error("No valid rows found after validation.")
            else:
                st.success(f"✅ {len(parsed_df)} valid records parsed.")
                st.dataframe(parsed_df.head(20), use_container_width=True)
                ca,cb = st.columns(2)
                with ca:
                    if st.button("➕  Merge into Ledger", use_container_width=True):
                        combined = pd.concat(
                            [st.session_state["ledger_df"],parsed_df],
                            ignore_index=True
                        ).drop_duplicates(subset=["Major_Code","Sub_Major_Code","Minor_Code"])
                        st.session_state["ledger_df"] = combined
                        log_action("Merged",
                                   f"{len(parsed_df)} from '{uploaded.name}'. Total:{len(combined)}.")
                        st.success(f"Merged. Total: {len(combined):,}")
                        st.rerun()
                with cb:
                    if st.button("🔄  Replace Entire Ledger", type="primary",
                                 use_container_width=True):
                        st.session_state["ledger_df"] = parsed_df
                        log_action("Replaced",
                                   f"With '{uploaded.name}' ({len(parsed_df)} records).")
                        st.success(f"Replaced with {len(parsed_df):,} records.")
                        st.rerun()

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 5 — LEDGER EXPLORER
# ═══════════════════════════════════════════════════════════════════════════════
with tab5:
    st.markdown("## 📊  Master Ledger Explorer")
    st.markdown("View, filter, and export the complete active ledger.")
    df = st.session_state["ledger_df"]

    r1,r2,r3,r4 = st.columns(4)
    r1.metric("Total Records",   f"{len(df):,}")
    r2.metric("Major Heads",     df["Major_Code"].nunique())
    r3.metric("Sub-Major Heads", df.groupby(["Major_Code","Sub_Major_Code"]).ngroups)
    r4.metric("Minor Heads",     df["Minor_Code"].nunique())

    st.markdown("---")
    fb1,fb2 = st.columns([1,2])
    with fb1:
        mf_o = ["— All Major Heads —"] + sorted(
            (df["Major_Code"]+"  |  "+df["Major_Name"]).unique().tolist())
        mf_d = st.selectbox("Filter by Major Head", mf_o, key="t5_mj")
        mf_t = st.text_input("or type Major Code", placeholder="2055",
                              max_chars=4, key="t5_mj_txt").strip()
        if mf_t.isdigit(): mf_t = mf_t.zfill(4)
    with fb2:
        tf = st.text_input("Text filter (searches Minor Name and Major Name):",
                            placeholder="e.g. Hospital, Salary, Defence ...",
                            key="t5_tf")

    disp = df.copy()
    if mf_t:
        disp = disp[disp["Major_Code"]==mf_t]
    elif mf_d != "— All Major Heads —":
        disp = disp[disp["Major_Code"]==mf_d.split("  |  ")[0].strip()]
    if tf.strip():
        disp = disp[
            disp["Minor_Name"].str.contains(tf,case=False,na=False) |
            disp["Major_Name"].str.contains(tf,case=False,na=False)
        ]

    st.dataframe(disp.reset_index(drop=True), use_container_width=True, height=500)
    st.caption(f"Showing {len(disp):,} of {len(df):,} total records.")

    st.markdown("---")
    st.markdown("### 💾  Export Active Ledger")
    ex1,ex2 = st.columns([1,2])
    with ex1:
        ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        st.download_button(
            label="⬇️  Download Full Ledger (.xlsx)",
            data=df_to_excel_bytes(df),
            file_name=f"LMMHA_Ledger_{ts}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )
        log_action("Export", f"Ledger exported. {len(df)} records.")
    with ex2:
        st.markdown(
            '<div class="info-box">Exports all active session data in the 6-column '
            'LMMHA schema. <b>Save regularly</b> — data is lost when browser closes.</div>',
            unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 6 — AUDIT TRAIL
# ═══════════════════════════════════════════════════════════════════════════════
with tab6:
    st.markdown("## 🕒  Session Audit Trail")
    st.markdown("Complete time-stamped log of every action in this session.")
    audit = st.session_state["audit_log"]

    if not audit:
        st.info("No actions recorded yet in this session.")
    else:
        adf = pd.DataFrame(audit[::-1])
        st.dataframe(
            adf, use_container_width=True, height=460,
            column_config={
                "Timestamp": st.column_config.TextColumn("Timestamp",    width=200),
                "Action":    st.column_config.TextColumn("Action",       width=200),
                "Details":   st.column_config.TextColumn("Details",      width="large"),
            },
        )
        st.markdown("---")
        al1,al2 = st.columns([1,2])
        with al1:
            ts2 = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            st.download_button(
                label="⬇️  Download Audit Log (.xlsx)",
                data=df_to_excel_bytes(adf),
                file_name=f"LMMHA_Audit_{ts2}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
            )
        with al2:
            if st.button("🗑️  Clear Audit Log", key="clr_audit"):
                st.session_state["audit_log"] = []
                st.success("Audit log cleared.")
                st.rerun()

        st.markdown("---")
        a1,a2,a3 = st.columns(3)
        a1.metric("Total Events Logged", len(audit))
        ac = pd.Series([a["Action"] for a in audit]).value_counts()
        a2.metric("Most Common Action", ac.index[0] if len(ac) else "—")
        a3.metric("Unique Action Types", len(ac))
        if not ac.empty:
            st.markdown("### Action Frequency")
            fdf = ac.reset_index()
            fdf.columns = ["Action","Count"]
            st.dataframe(fdf, use_container_width=True, height=200)
