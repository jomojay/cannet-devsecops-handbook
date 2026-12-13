// Application Gateway WAF v2 policy for partner-facing APIs (P3 CanNet Open API).
// Prevention mode, Microsoft Default Rule Set 2.1, bot protection, per-client rate limit.
// Handbook chapters 05 and 13.2. Tune exclusions from Sentinel data, never by turning rules off.

param location string
param name string
param tags object

resource waf 'Microsoft.Network/ApplicationGatewayWebApplicationFirewallPolicies@2024-05-01' = {
  name: name
  location: location
  tags: tags
  properties: {
    policySettings: {
      state: 'Enabled'
      mode: 'Prevention'
      requestBodyCheck: true
      maxRequestBodySizeInKb: 128
      fileUploadLimitInMb: 10
      requestBodyInspectLimitInKB: 128
    }
    managedRules: {
      managedRuleSets: [
        { ruleSetType: 'Microsoft_DefaultRuleSet', ruleSetVersion: '2.1' }
        { ruleSetType: 'Microsoft_BotManagerRuleSet', ruleSetVersion: '1.1' }
      ]
    }
    customRules: [
      {
        name: 'RateLimitPerClientIp'
        priority: 10
        ruleType: 'RateLimitRule'
        rateLimitDuration: 'OneMin'
        rateLimitThreshold: 600
        groupByUserSession: [
          { groupByVariables: [ { variableName: 'ClientAddr' } ] }
        ]
        action: 'Block'
        matchConditions: [
          {
            matchVariables: [ { variableName: 'RequestUri' } ]
            operator: 'BeginsWith'
            matchValues: [ '/v1/' ]
          }
        ]
      }
    ]
  }
}

output id string = waf.id
