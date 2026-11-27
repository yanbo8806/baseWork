---
name: work-partner-diligence
description: 合作方初筛、企业信誉、股东关联、供应商风险和合作前核查；组合企查查工商、风险、经营 MCP，给出带来源的核查清单。
---

# 合作方核查

1. 确认企业全称或统一社会信用代码。简称/同名公司先通过工商 MCP `get_company_by_query` 找到候选，未锁定主体之前不混合结果。
2. 检查 `queryIntegrationStatus`。企查查未配置时说明“企查查待配置 API Key”，列需要的信息和下一步；不编造评级、诉讼、股东或风险记录。
3. 先查 `get_company_registration_info`，确认存续状态与统一代码，再按用户问题调用 `get_shareholder_info`、`get_external_investments`、`get_actual_controller`。股东、实控人、UBO 是不同口径，不要混淆。优先使用官方已穿透结果，不递归遍历无限关联企业。
4. 风险初筛默认先查 `get_business_exception`、`get_dishonest_info`、`get_judgment_debtor_info` 或 `get_administrative_penalty`，根据需求选择其中最多 3 项。所有工具名与参数以服务实际发现的 schema 为准。
5. 资质或信誉需要时，使用经营服务 `get_qualifications`、`get_credit_evaluation`、`get_administrative_license`。评级只有工具返回来源、主体、日期时才能引用；不要自行造一个分数冒充企查查评级。
6. 默认总外部查询不超过 8 次，禁用无目的翻页和高管个人背景调查。查询可能消耗服务积分；结果明确展示已查询类别与未查询类别。
7. 输出：主体信息、关联企业/股权关系、已发现事项（来源+日期+状态）、未知或无权限项、建议补充文件、合作审核待办。未发现记录不等于无风险；失信/案件需区分历史、解除和当前状态，最后结论留给人工审核。
8. 服务不可用时，不从模型记忆补充企业注册地、母子公司、同名候选、股权关系等具体事实，也不声称企业名称不唯一。保留用户提供的全称，请用户补充统一社会信用代码以便后续核验即可。只列本次所需的服务配置和材料，不展示无关服务或内部工具名称。
