# BAD 4: a second storage account for "quick" data exports, created without the secure defaults.
resource "azurerm_storage_account" "exports" {
  name                            = "stcardhubexports001"
  resource_group_name             = azurerm_resource_group.lab.name
  location                        = azurerm_resource_group.lab.location
  account_tier                    = "Standard"
  account_replication_type        = "LRS"
  min_tls_version                 = "TLS1_0"
  https_traffic_only_enabled      = false
  allow_nested_items_to_be_public = true
  public_network_access_enabled   = true
}
