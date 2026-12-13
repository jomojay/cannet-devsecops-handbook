// Private AKS cluster to the CanNet baseline (handbook chapter 11):
// private API server, Entra ID only (no local accounts), Azure RBAC, Workload ID, Cilium network
// policy, Azure Policy add-on, Defender for Containers, egress forced through the hub firewall.

param location string
param name string
param subnetId string
param logAnalyticsWorkspaceId string
param kubernetesVersion string = '1.33'
param adminGroupObjectIds array
param tags object

resource aks 'Microsoft.ContainerService/managedClusters@2025-01-01' = {
  name: name
  location: location
  tags: tags
  identity: { type: 'SystemAssigned' }
  sku: { name: 'Base', tier: 'Standard' }
  properties: {
    kubernetesVersion: kubernetesVersion
    dnsPrefix: name
    enableRBAC: true
    disableLocalAccounts: true
    aadProfile: {
      managed: true
      enableAzureRBAC: true
      adminGroupObjectIDs: adminGroupObjectIds
    }
    apiServerAccessProfile: {
      enablePrivateCluster: true
      enablePrivateClusterPublicFQDN: false
    }
    oidcIssuerProfile: { enabled: true }
    securityProfile: {
      workloadIdentity: { enabled: true }
      imageCleaner: { enabled: true, intervalHours: 24 }
      defender: {
        logAnalyticsWorkspaceResourceId: logAnalyticsWorkspaceId
        securityMonitoring: { enabled: true }
      }
    }
    autoUpgradeProfile: {
      upgradeChannel: 'patch'
      nodeOSUpgradeChannel: 'NodeImage'
    }
    networkProfile: {
      networkPlugin: 'azure'
      networkPluginMode: 'overlay'
      networkDataplane: 'cilium'
      networkPolicy: 'cilium'
      outboundType: 'userDefinedRouting'
      loadBalancerSku: 'standard'
    }
    addonProfiles: {
      azurepolicy: { enabled: true }
      azureKeyvaultSecretsProvider: {
        enabled: true
        config: { enableSecretRotation: 'true', rotationPollInterval: '2m' }
      }
      omsagent: {
        enabled: true
        config: { logAnalyticsWorkspaceResourceID: logAnalyticsWorkspaceId }
      }
    }
    agentPoolProfiles: [
      {
        name: 'system'
        mode: 'System'
        count: 3
        vmSize: 'Standard_D4ds_v5'
        osSKU: 'AzureLinux'
        availabilityZones: [ '1', '2', '3' ]
        vnetSubnetID: subnetId
        nodeTaints: [ 'CriticalAddonsOnly=true:NoSchedule' ]
        enableNodePublicIP: false
        enableEncryptionAtHost: true
        osDiskType: 'Ephemeral'
        osDiskSizeGB: 128
        maxPods: 110
      }
      {
        name: 'workload'
        mode: 'User'
        count: 3
        vmSize: 'Standard_D8ds_v5'
        osSKU: 'AzureLinux'
        availabilityZones: [ '1', '2', '3' ]
        vnetSubnetID: subnetId
        enableNodePublicIP: false
        enableEncryptionAtHost: true
        osDiskType: 'Ephemeral'
        osDiskSizeGB: 128
        maxPods: 110
      }
    ]
  }
}

output id string = aks.id
output oidcIssuerUrl string = aks.properties.oidcIssuerProfile.issuerURL
