// Hub network: Azure Firewall Premium (IDPS + threat intelligence in deny mode), Bastion, logging.
// Handbook chapter 05. All spoke traffic is routed here by user-defined routes.

@description('Azure region')
param location string

@description('Name prefix, e.g. cnb-prod-weu')
param prefix string

@description('Hub address space')
param addressSpace string = '10.0.0.0/16'

@description('Premium in production (IDPS, TLS inspection). Standard is allowed for short-lived labs to reduce cost.')
@allowed([ 'Premium', 'Standard' ])
param firewallTier string = 'Premium'

@description('Log Analytics workspace ID for diagnostics')
param logAnalyticsWorkspaceId string

param tags object

var firewallSubnet = cidrSubnet(addressSpace, 24, 0)
var bastionSubnet = cidrSubnet(addressSpace, 24, 1)
var gatewaySubnet = cidrSubnet(addressSpace, 24, 2)

resource vnet 'Microsoft.Network/virtualNetworks@2024-05-01' = {
  name: '${prefix}-vnet-hub'
  location: location
  tags: tags
  properties: {
    addressSpace: { addressPrefixes: [ addressSpace ] }
    subnets: [
      { name: 'AzureFirewallSubnet', properties: { addressPrefix: firewallSubnet } }
      { name: 'AzureBastionSubnet', properties: { addressPrefix: bastionSubnet } }
      { name: 'GatewaySubnet', properties: { addressPrefix: gatewaySubnet } }
    ]
  }
}

resource fwPip 'Microsoft.Network/publicIPAddresses@2024-05-01' = {
  name: '${prefix}-pip-fw'
  location: location
  tags: tags
  sku: { name: 'Standard' }
  zones: [ '1', '2', '3' ]
  properties: { publicIPAllocationMethod: 'Static' }
}

resource fwPolicy 'Microsoft.Network/firewallPolicies@2024-05-01' = {
  name: '${prefix}-fwpol'
  location: location
  tags: tags
  properties: {
    sku: { tier: firewallTier }
    threatIntelMode: 'Deny'
    intrusionDetection: firewallTier == 'Premium' ? { mode: 'Deny' } : null
    dnsSettings: { enableProxy: true }
  }
}

// Default outbound allow list: only what platforms genuinely need. Everything else is denied.
resource fwRules 'Microsoft.Network/firewallPolicies/ruleCollectionGroups@2024-05-01' = {
  parent: fwPolicy
  name: 'platform-baseline'
  properties: {
    priority: 200
    ruleCollections: [
      {
        ruleCollectionType: 'FirewallPolicyFilterRuleCollection'
        name: 'allow-platform-fqdns'
        priority: 210
        action: { type: 'Allow' }
        rules: [
          {
            ruleType: 'ApplicationRule'
            name: 'aks-required'
            sourceAddresses: [ '10.0.0.0/8' ]
            protocols: [ { protocolType: 'Https', port: 443 } ]
            fqdnTags: [ 'AzureKubernetesService' ]
          }
          {
            ruleType: 'ApplicationRule'
            name: 'package-feeds'
            sourceAddresses: [ '10.0.0.0/8' ]
            protocols: [ { protocolType: 'Https', port: 443 } ]
            targetFqdns: [ 'pkgs.dev.azure.com', '*.pkgs.visualstudio.com' ]
          }
        ]
      }
    ]
  }
}

resource firewall 'Microsoft.Network/azureFirewalls@2024-05-01' = {
  name: '${prefix}-fw'
  location: location
  tags: tags
  zones: [ '1', '2', '3' ]
  dependsOn: [ fwRules ]
  properties: {
    sku: { name: 'AZFW_VNet', tier: firewallTier }
    firewallPolicy: { id: fwPolicy.id }
    ipConfigurations: [
      {
        name: 'ipconfig'
        properties: {
          subnet: { id: '${vnet.id}/subnets/AzureFirewallSubnet' }
          publicIPAddress: { id: fwPip.id }
        }
      }
    ]
  }
}

resource bastionPip 'Microsoft.Network/publicIPAddresses@2024-05-01' = {
  name: '${prefix}-pip-bastion'
  location: location
  tags: tags
  sku: { name: 'Standard' }
  properties: { publicIPAllocationMethod: 'Static' }
}

resource bastion 'Microsoft.Network/bastionHosts@2024-05-01' = {
  name: '${prefix}-bastion'
  location: location
  tags: tags
  sku: { name: 'Standard' }
  properties: {
    disableCopyPaste: true
    enableTunneling: true
    ipConfigurations: [
      {
        name: 'ipconfig'
        properties: {
          subnet: { id: '${vnet.id}/subnets/AzureBastionSubnet' }
          publicIPAddress: { id: bastionPip.id }
        }
      }
    ]
  }
}

resource fwDiag 'Microsoft.Insights/diagnosticSettings@2021-05-01-preview' = {
  name: 'to-sentinel'
  scope: firewall
  properties: {
    workspaceId: logAnalyticsWorkspaceId
    logAnalyticsDestinationType: 'Dedicated'
    logs: [ { categoryGroup: 'allLogs', enabled: true } ]
  }
}

output vnetId string = vnet.id
output vnetName string = vnet.name
output firewallPrivateIp string = firewall.properties.ipConfigurations[0].properties.privateIPAddress
