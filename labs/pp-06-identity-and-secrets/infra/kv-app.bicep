// PP-06 step 3: an app that reads a secret from Key Vault with its own managed identity.
// No connection string, key or password is stored in the app, the pipeline or this file.
targetScope = 'resourceGroup'

@description('Short lower-case prefix, for example cnbjo (globally unique names are derived from it)')
@minLength(3)
@maxLength(10)
param prefix string
param location string = resourceGroup().location

@description('Object ID of YOUR user, so you can set the secret value once (Key Vault Secrets Officer)')
param operatorObjectId string = ''

var suffix = uniqueString(resourceGroup().id)
var kvSecretsUser = '4633458b-17de-408a-b874-0445c86b69e6'     // Key Vault Secrets User (read secret values)
var kvSecretsOfficer = 'b86a8fe4-44ce-4948-aee5-eccb2c155cd7'  // Key Vault Secrets Officer (manage secrets)

resource kv 'Microsoft.KeyVault/vaults@2024-11-01' = {
  name: '${prefix}-kv-${take(suffix, 6)}'
  location: location
  properties: {
    tenantId: subscription().tenantId
    sku: { family: 'A', name: 'standard' }
    enableRbacAuthorization: true          // no access policies: who may read is an Azure role assignment
    enableSoftDelete: true
    softDeleteRetentionInDays: 7
    enablePurgeProtection: true
    publicNetworkAccess: 'Enabled'         // lab: App Service reaches it over the internet; production uses a private endpoint
    networkAcls: { defaultAction: 'Allow', bypass: 'AzureServices' }
  }
}

resource plan 'Microsoft.Web/serverfarms@2024-04-01' = {
  name: '${prefix}-plan'
  location: location
  kind: 'linux'
  sku: { name: 'B1' }
  properties: { reserved: true }
}

resource app 'Microsoft.Web/sites@2024-04-01' = {
  name: '${prefix}-app-${take(suffix, 6)}'
  location: location
  identity: { type: 'SystemAssigned' }
  properties: {
    serverFarmId: plan.id
    httpsOnly: true
    siteConfig: {
      linuxFxVersion: 'PYTHON|3.12'
      minTlsVersion: '1.2'
      ftpsState: 'Disabled'
      http20Enabled: true
      healthCheckPath: '/health'
      appCommandLine: 'gunicorn --bind=0.0.0.0 --timeout 60 app:app'
      appSettings: [
        { name: 'KEY_VAULT_URL', value: kv.properties.vaultUri }
        // Key Vault reference: App Service resolves it with the app's managed identity at start-up.
        { name: 'PROCESSOR_API_KEY', value: '@Microsoft.KeyVault(VaultName=${kv.name};SecretName=processor-api-key)' }
        { name: 'SCM_DO_BUILD_DURING_DEPLOYMENT', value: 'true' }
      ]
    }
  }
}

resource appCanRead 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(kv.id, app.id, kvSecretsUser)
  scope: kv
  properties: {
    principalId: app.identity.principalId
    principalType: 'ServicePrincipal'
    roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', kvSecretsUser)
  }
}

resource operatorCanSet 'Microsoft.Authorization/roleAssignments@2022-04-01' = if (!empty(operatorObjectId)) {
  name: guid(kv.id, operatorObjectId, kvSecretsOfficer)
  scope: kv
  properties: {
    principalId: operatorObjectId
    principalType: 'User'
    roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', kvSecretsOfficer)
  }
}

output appUrl string = 'https://${app.properties.defaultHostName}'
output keyVaultName string = kv.name
output appPrincipalId string = app.identity.principalId
