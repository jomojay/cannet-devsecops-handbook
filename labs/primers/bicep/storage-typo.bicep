// Bicep primer: the same file with one typo, to see a compile error.
param location string = resourceGroup().location
param name string

resource sa 'Microsoft.Storage/storageAccounts@2023-05-01' = {
  name: name
  locaton: location
  sku: { name: 'Standard_LRS' }
  kind: 'StorageV2'
}
