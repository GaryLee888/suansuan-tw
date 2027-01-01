/* 《算算日子 SuanSuan》前端即時精算互動腳本（零外部依賴、0ms 即時響應） */
(function () {
  "use strict";

  const PENSION_BRACKETS_2026 = [
    1500, 3000, 4500, 6000, 7500, 8700, 9900, 11100, 12540, 13500, 15840,
    16500, 17280, 17880, 19047, 20008, 21009, 22000, 23100, 24000, 25250,
    26400, 27600, 28590, 29500, 30300, 31800, 33300, 34800, 36300, 38200,
    40100, 42000, 43900, 45800, 48200, 50600, 53000, 55400, 57800, 60800,
    63800, 66800, 69800, 72800, 76500, 80200, 83900, 87600, 92100, 96600,
    101100, 105600, 110100, 115500, 120900, 126300, 131700, 137100, 142500,
    147900, 150000
  ];
  const PENSION_BRACKETS_2027 = PENSION_BRACKETS_2026.map(function (b) { return b === 30300 ? 30900 : b; });

  function fmt(num) {
    return Math.round(num).toLocaleString("zh-TW");
  }

  function lookupBracket(val, brackets) {
    for (let i = 0; i < brackets.length; i++) {
      if (val <= brackets[i]) return brackets[i];
    }
    return brackets[brackets.length - 1];
  }

  function initSalaryCalc() {
    const root = document.getElementById("salary-calc-app");
    if (!root || !window.SUANSUAN_RULES) return;

    const salaryInput = document.getElementById("sal-amount");
    const salaryRange = document.getElementById("sal-range");
    const yearSelect = document.getElementById("sal-year");
    const depSelect = document.getElementById("sal-dep");
    const penRange = document.getElementById("sal-pen");
    const taxSelect = document.getElementById("sal-tax");

    function update() {
      const yrKey = yearSelect.value || "2027";
      const yr = window.SUANSUAN_RULES.salary_rules[yrKey];
      const sal = Math.max(0, parseInt(salaryInput.value || "0", 10));
      const dep = Math.min(3, Math.max(0, parseInt(depSelect.value || "0", 10)));
      const penPct = parseFloat(penRange.value || "0");
      const taxPct = parseFloat(taxSelect.value || "5");

      document.getElementById("sal-pen-label").textContent = penPct + "%";

      const laborB = lookupBracket(sal, yr.labor_brackets);
      const nhiB = lookupBracket(sal, yr.nhi_brackets);
      const penB = lookupBracket(Math.max(sal, yr.min_monthly_wage), yrKey === "2027" ? PENSION_BRACKETS_2027 : PENSION_BRACKETS_2026);

      const ordRate = yr.labor_ordinary_rate || 0.115;
      const empInsRate = yr.employment_insurance_rate || 0.01;
      const empB = lookupBracket(sal, yr.employment_insurance_brackets || yr.labor_brackets);
      const laborFee =
        Math.round(laborB * ordRate * yr.labor_employee_share) +
        Math.round(empB * empInsRate * yr.labor_employee_share);
      const singleNhi = Math.round(nhiB * yr.nhi_rate * yr.nhi_employee_share);
      const nhiFee = singleNhi * (1 + dep);
      const volPen = Math.round(penB * (penPct / 100));
      const empPen = Math.round(penB * yr.employer_pension_rate);
      const net = sal - laborFee - nhiFee - volPen;
      const taxSaved = Math.round(volPen * 12 * (taxPct / 100));

      document.getElementById("res-sal-net").textContent = "NT$ " + fmt(net);
      document.getElementById("res-sal-annual").textContent = "年實領約 NT$ " + fmt(net * 12);
      document.getElementById("res-sal-labor").textContent = "- NT$ " + fmt(laborFee) + " (級距 " + fmt(laborB) + ")";
      document.getElementById("res-sal-nhi").textContent = "- NT$ " + fmt(nhiFee) + " (級距 " + fmt(nhiB) + ")";
      document.getElementById("res-sal-volpen").textContent = "- NT$ " + fmt(volPen);
      document.getElementById("res-sal-emppen").textContent = "+ NT$ " + fmt(empPen) + " /月";
      document.getElementById("res-sal-taxsaved").textContent = "NT$ " + fmt(taxSaved) + " /年";
    }

    salaryRange.addEventListener("input", function () {
      salaryInput.value = salaryRange.value;
      update();
    });
    salaryInput.addEventListener("input", function () {
      salaryRange.value = salaryInput.value;
      update();
    });
    [yearSelect, depSelect, penRange, taxSelect].forEach(function (el) {
      el.addEventListener("input", update);
      el.addEventListener("change", update);
    });
    update();
  }

  function initRentCalc() {
    const root = document.getElementById("rent-calc-app");
    if (!root || !window.SUANSUAN_RULES) return;

    const countyEl = document.getElementById("rent-county");
    const districtEl = document.getElementById("rent-district");
    const membersEl = document.getElementById("rent-members");
    const incomeEl = document.getElementById("rent-income");
    const statusEl = document.getElementById("rent-status");
    const actualEl = document.getElementById("rent-actual"); const sameAddressAreaEl = document.getElementById("rent-same-address-area"); const sameAddressResultEl = document.getElementById("rent-same-address-result"); function updateSameAddress() { if (!sameAddressAreaEl || !sameAddressResultEl) return; const area = parseFloat(sameAddressAreaEl.value) || 0; const cap = Math.floor(area / 6.88); sameAddressResultEl.textContent = "同址上限＝稅籍面積÷6.88，無條件捨去；" + area + "㎡÷6.88＝" + cap + " 戶（例：41.28㎡÷6.88＝6 戶）。"; } if (sameAddressAreaEl) { sameAddressAreaEl.addEventListener("input", updateSameAddress); updateSameAddress(); }

    const vulnEl = document.getElementById("rent-vulnerable");
    const minorEl = document.getElementById("rent-minor-children");
    const newbornEl = document.getElementById("rent-newborn-children");
    function syncDistricts() {
      if (!districtEl) return;
      const cfg0 = window.SUANSUAN_RULES.rent_subsidy;
      const c0 = cfg0.counties.find(function (c) { return c.slug === countyEl.value; }) || cfg0.counties[0];
      const groups = c0.district_groups || [];
      districtEl.innerHTML = groups.length
        ? groups.map(function (g, i) { return '<option value="' + i + '">' + g.label + "</option>"; }).join("")
        : '<option value="0">全縣市適用（無行政區分組）</option>';
      districtEl.disabled = !groups.length;
    }

    function update() {
      const cfg = window.SUANSUAN_RULES.rent_subsidy;
      const slug = countyEl.value;
      const county = cfg.counties.find(function (c) { return c.slug === slug; }) || cfg.counties[0];
      const members = Math.max(1, parseInt(membersEl.value || "1", 10));
      const income = Math.max(0, parseInt(incomeEl.value || "0", 10));
      let statusKey = statusEl.value;
      let vulnerable = vulnEl ? vulnEl.value : "";
      if (["low_income","mid_low_income","social_vulnerable"].indexOf(statusKey) !== -1 && !vulnerable) vulnerable = statusKey;
      const minorChildren = minorEl ? Math.max(0, parseInt(minorEl.value || "0", 10)) : 0;
      const newbornChildren = newbornEl ? Math.max(0, parseInt(newbornEl.value || "0", 10)) : 0;
      if (newbornChildren > 0) { const t = Math.max(minorChildren, newbornChildren); statusKey = t === 1 ? "newborn_2026_1" : (t === 2 ? "newborn_2026_2" : "newborn_2026_3_plus"); }
      const actualRent = Math.max(0, parseInt(actualEl.value || "0", 10));

      const perPerson = Math.round(income / members);
      const weddingChildList = cfg.wedding_child_statuses || [];
      const isWeddingOrChild = weddingChildList.indexOf(statusKey) !== -1;
      const applicableLimit = isWeddingOrChild
        ? county.income_limit_per_person
        : (county.income_limit_3x || county.income_limit_per_person);
      const rentCap = county.rent_cap || 39000;
      const rentWithinCap = actualRent <= rentCap;
      const eligible = perPerson < applicableLimit && rentWithinCap;
      let statusMult = cfg.multipliers[statusKey] || 1.0;
      if (minorChildren > 3 && statusKey.indexOf("children_pre2026") === 0) statusMult = 1.8 + 0.2 * (minorChildren - 3);
      if (newbornChildren > 0 && Math.max(minorChildren, newbornChildren) > 3) statusMult = 3.0 + 0.5 * (Math.max(minorChildren, newbornChildren) - 3);
      const mult = Math.round(Math.max(statusMult, cfg.multipliers[vulnerable] || 1.0) * 100) / 100;

      const groups = county.district_groups || [];
      const group = groups.length ? groups[Math.min(groups.length - 1, Math.max(0, parseInt((districtEl && districtEl.value) || "0", 10)))] : county;
      let base = group.tier2;
      if ((vulnerable === "low_income" && members >= 2) || (vulnerable === "mid_low_income" && members >= 3)) {
        base = group.tier1;
      } else if (statusKey === "single_under_40" && members === 1) {
        base = group.tier3;
      }

      const raw = Math.round(base * mult);
      const monthly = eligible ? Math.min(raw, actualRent) : 0;

      const statusBadge = document.getElementById("res-rent-status");
      const limitTag = isWeddingOrChild ? "婚育3.5倍門檻" : "一般3倍門檻";
      if (eligible) {
        statusBadge.textContent = "✅ 所得符合" + limitTag + "（每人月均 $" + fmt(perPerson) + " < $" + fmt(applicableLimit) + "），仍須通過其他審查";
        statusBadge.style.color = "#A7F3D0";
      } else if (!rentWithinCap) {
        statusBadge.textContent = "⚠️ 月租超過上限 $" + fmt(rentCap) + "，不符合申請資格";
        statusBadge.style.color = "#FCA5A5";
      } else {
        statusBadge.textContent = "⚠️ 超過" + limitTag + "（每人月均 $" + fmt(perPerson) + " ≥ $" + fmt(applicableLimit) + "）";
        statusBadge.style.color = "#FCA5A5";
      }

      document.getElementById("res-rent-monthly").textContent = "NT$ " + fmt(monthly) + " /月";
      document.getElementById("res-rent-annual").textContent = "一年共補貼 NT$ " + fmt(monthly * 12);
      document.getElementById("res-rent-base").textContent = "NT$ " + fmt(base);
      document.getElementById("res-rent-mult").textContent = mult + " 倍";
      document.getElementById("res-rent-net").textContent = "NT$ " + fmt(Math.max(0, actualRent - monthly)) + " /月";
    }

    countyEl.addEventListener("change", syncDistricts);
    [countyEl, districtEl, membersEl, incomeEl, statusEl, actualEl, areaEl, vulnEl, minorEl, newbornEl].filter(Boolean).forEach(function (el) {
      el.addEventListener("input", update);
      el.addEventListener("change", update);
    });
    syncDistricts();
    update();
  }

  function initChildcareCalc() {
    const root = document.getElementById("childcare-calc-app");
    if (!root || !window.SUANSUAN_RULES) return;

    const orderEl = document.getElementById("cc-order");
    const modeEl = document.getElementById("cc-mode");
    const incomeEl2 = document.getElementById("cc-income-status");
    const salEl = document.getElementById("cc-salary");
    const monthsEl = document.getElementById("cc-months");
    const daysEl = document.getElementById("cc-days");

    function update() {
      const cc = window.SUANSUAN_RULES.childcare;
      const yr = window.SUANSUAN_RULES.salary_rules["2027"];
      const orderKey = orderEl.value;
      const mode = modeEl.value;
      const sal = Math.max(0, parseInt(salEl.value || "0", 10));
      const months = Math.max(0, Math.min(9, parseInt(monthsEl.value || "6", 10)));
      const days = Math.max(0, Math.min(60, parseInt(daysEl.value || "10", 10)));

      const extra = (cc.low_income_extra || {})[(incomeEl2 && incomeEl2.value) || "none"] || 0;
      const map = {
        self_care: cc.self_care_allowance[orderKey],
        public: cc.public_daycare_subsidy[orderKey] + extra,
        quasi_public: cc.quasi_public_daycare_subsidy[orderKey] + extra
      };
      const monthlySub = map[mode] || map.self_care;
      const laborB = lookupBracket(sal, yr.employment_insurance_brackets || yr.labor_brackets);
      const leaveMonthly = Math.min(cc.parental_leave_monthly_cap || 40480, Math.round(laborB * cc.parental_leave_rate));
      const dailyBenefit = Math.round((leaveMonthly / 30) * days);

      document.getElementById("res-cc-monthly").textContent = "NT$ " + fmt(monthlySub) + " /月";
      document.getElementById("res-cc-annual").textContent = "每年領取 NT$ " + fmt(monthlySub * 12);
      document.getElementById("res-cc-leave-m").textContent = "NT$ " + fmt(leaveMonthly) + " /月（共 " + fmt(leaveMonthly * months) + "）";
      document.getElementById("res-cc-daily").textContent = "請 " + days + " 天可領 NT$ " + fmt(dailyBenefit);
    }

    [orderEl, modeEl, incomeEl2, salEl, monthsEl, daysEl].filter(Boolean).forEach(function (el) {
      el.addEventListener("input", update);
      el.addEventListener("change", update);
    });
    update();
  }

  function initMortgageCalc() {
    const root = document.getElementById("mortgage-calc-app");
    if (!root) return;

    const wanEl = document.getElementById("mg-wan");
    const yearsEl = document.getElementById("mg-years");
    const rateEl = document.getElementById("mg-rate");
    const graceEl = document.getElementById("mg-grace");
    const extraEl = document.getElementById("mg-extra");

    function calcPmt(p, rPct, m) {
      if (m <= 0 || p <= 0) return 0;
      if (rPct <= 0) return p / m;
      const r = rPct / 100 / 12;
      const f = Math.pow(1 + r, m);
      return (p * r * f) / (f - 1);
    }

    function update() {
      const wan = Math.max(10, parseFloat(wanEl.value || "1000"));
      const principal = Math.round(wan * 10000);
      const years = Math.max(5, parseInt(yearsEl.value || "30", 10));
      const rate = Math.max(0, parseFloat(rateEl.value || "1.9"));
      const grace = Math.min(years - 1, Math.max(0, parseInt(graceEl.value || "0", 10)));
      const extra = Math.max(0, parseInt(extraEl.value || "0", 10));

      const totalM = years * 12;
      const graceM = grace * 12;
      const repayM = totalM - graceM;
      const mRate = rate / 100 / 12;

      const gracePay = graceM > 0 ? Math.round(principal * mRate) : 0;
      const pmtRaw = calcPmt(principal, rate, repayM);
      const pmt = Math.round(pmtRaw);
      const totalInterest = Math.max(0, gracePay * graceM + Math.round(pmtRaw * repayM) - principal);

      let savedInt = 0;
      let savedM = 0;
      if (extra > 0 && repayM > 0) {
        let bal = principal;
        let simM = 0;
        let simInt = gracePay * graceM;
        const target = pmtRaw + extra;
        while (bal > 0.5 && simM < repayM) {
          const ip = bal * mRate;
          const pp = target - ip;
          if (pp <= 0) break;
          if (pp >= bal) {
            simInt += ip;
            bal = 0;
            simM++;
            break;
          }
          simInt += ip;
          bal -= pp;
          simM++;
        }
        savedInt = Math.max(0, totalInterest - Math.round(simInt));
        savedM = Math.max(0, repayM - simM);
      }

      document.getElementById("res-mg-pmt").textContent = "NT$ " + fmt(pmt) + " /月";
      document.getElementById("res-mg-grace").textContent = grace > 0
        ? "前 " + grace + " 年寬限期月繳 NT$ " + fmt(gracePay)
        : "無寬限期・本息平均攤還";
      document.getElementById("res-mg-interest").textContent = "NT$ " + fmt(totalInterest);
      document.getElementById("res-mg-income").textContent = "建議家庭月收 ≥ NT$ " + fmt(pmt * 3);
      document.getElementById("res-mg-saved").textContent = extra > 0
        ? "省息 NT$ " + fmt(savedInt) + "（提早 " + Math.floor(savedM / 12) + "年" + (savedM % 12) + "月還清）"
        : "輸入上方提前還款金額即可試算";
    }

    [wanEl, yearsEl, rateEl, graceEl, extraEl].forEach(function (el) {
      el.addEventListener("input", update);
      el.addEventListener("change", update);
    });
    update();
  }

  function initShareButtons() {
    document.querySelectorAll("[data-copy-share]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        const url = window.location.href;
        const title = document.title;
        const text = "我用《算算日子》阿算的精算機算了一下「" + title + "」，超清楚！傳給你一起算看看 👉 " + url;
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(text).then(function () {
            const orig = btn.textContent;
            btn.textContent = "✅ 已複製試算連結！直接貼給另一半或 LINE";
            setTimeout(function () { btn.textContent = orig; }, 2600);
          });
        }
      });
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    initSalaryCalc();
    initRentCalc();
    initChildcareCalc();
    initMortgageCalc();
    initShareButtons();
  });
})();
