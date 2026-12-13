// CanNet Bank reference landing zone (training version). Handbook chapters 05, 09, 10, 11.
// Deploys: Log Analytics, hub (firewall, bastion), CardHub PCI spoke, Key Vault with private
// endpoint, private AKS, and a WAF policy for the partner API gateway.
//
// Deploy into a sandbox subscription only:
//   az group create -n rg-cnb-lab -l westeurope   (Nigeria profile: southafricanorth)
//   az deployment group create -g rg-cnb-lab -f main.bicep -p main.bicepparam
//
// In production these resources live in separate subscriptions under the management groups
// described in chapter 05 (Connectivity for the hub, PCI for CardHub).

targetScope = 'resourceGroup'

param location string = resourceGroup().location
param prefix string = 'cnb-lab-weu'

@description('Premium for production; Standard for a short-lived lab (PP-05) to reduce cost')
@allowed([ 'Premium', 'Standard' ])
param firewallTier string = 'Premium'

@description('Entra ID group object IDs that may administer AKS (activated through PIM)')
param aksAdminGroupObjectIds array

param tags object = {
  owner: 'platform-engineering'
  costCentre: 'CC-1042'
  dataClassification: 'confidential'
  pciScope: 'in-scope'
  environment: 'lab'
}

resource law 'Microsoft.OperationalInsights/workspaces@2023-09-01' = {
  name: '${prefix}-law'
  location: location
  tags: tags
  properties: {
    sku: { name: 'PerGB2018' }
    retentionInDays: 365
    publicNetworkAccessForIngestion: 'Enabled'
    publicNetworkAccessForQuery: 'Disabled'
  }
}

module hub 'modules/hub.bicep' = {
  name: 'hub'
  params: {
    location: location
    prefix: prefix
    logAnalyticsWorkspaceId: law.id
    tags: tags
    firewallTier: firewallTier
  }
}

module cardhubSpoke 'modules/spoke.bicep' = {
  name: 'spoke-cardhub'
  params: {
    location: location
    prefix: prefix
    appName: 'cardhub'
    addressSpace: '10.20.0.0/16'
    hubVnetName: hub.outputs.vnetName
    hubVnetId: hub.outputs.vnetId
    firewallPrivateIp: hub.outputs.firewallPrivateIp
    tags: tags
  }
}

resource kvDnsZone 'Microsoft.Network/privateDnsZones@2024-06-01' = {
  name: 'privatelink.vaultcore.azure.net'
  location: 'global'
  tags: tags
}

resource kvDnsLink 'Microsoft.Network/privateDnsZones/virtualNetworkLinks@2024-06-01' = {
  parent: kvDnsZone
  name: 'hub-link'
  location: 'global'
  properties: {
    registrationEnabled: false
    virtualNetwork: { id: hub.outputs.vnetId }
  }
}

module cardhubVault 'modules/keyvault.bicep' = {
  name: 'kv-cardhub'
  params: {
    location: location
    name: take('kv-cardhub-${uniqueString(resourceGroup().id)}', 24)
    privateEndpointSubnetId: cardhubSpoke.outputs.privateEndpointSubnetId
    privateDnsZoneId: kvDnsZone.id
    logAnalyticsWorkspaceId: law.id
    tags: tags
  }
}

module cardhubAks 'modules/aks.bicep' = {
  name: 'aks-cardhub'
  params: {
    location: location
    name: '${prefix}-aks-cardhub'
    subnetId: cardhubSpoke.outputs.workloadSubnetId
    logAnalyticsWorkspaceId: law.id
    adminGroupObjectIds: aksAdminGroupObjectIds
    tags: tags
  }
}

module partnerWaf 'modules/waf-policy.bicep' = {
  name: 'waf-openapi'
  params: {
    location: location
    name: '${prefix}-wafpol-openapi'
    tags: tags
  }
}

output keyVaultUri string = cardhubVault.outputs.uri
output aksOidcIssuer string = cardhubAks.outputs.oidcIssuerUrl
