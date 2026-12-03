locals {
  common_tags = {
    environment = "test"
    managed_by  = "terraform"
  }
}



data "http" "client_access" {
  url = "https://api.ipify.org?format=json"
}

locals {
  my_public_ip = jsondecode(data.http.client_access.response_body).ip
}

resource "azurerm_resource_group" "rg" {
  name     = var.rg_name
  location = var.location
  tags     = local.common_tags

}


resource "azurerm_mssql_server" "dbserver" {
  name                         = var.db_server_name
  location                     = azurerm_resource_group.rg.location
  resource_group_name          = azurerm_resource_group.rg.name
  version                      = var.mssql_version
  administrator_login          = "Serveradmin"
  administrator_login_password = "xxxxxxxxxxxxxx"

  tags = local.common_tags

}


resource "azurerm_mssql_firewall_rule" "client_access" {
  name             = var.sqlfw_rule_name
  server_id        = azurerm_mssql_server.dbserver.id
  start_ip_address = local.my_public_ip
  end_ip_address   = local.my_public_ip
}

resource "azurerm_mssql_database" "name" {
  name                = var.db_name
  server_id =           azurerm_mssql_server.dbserver.id 
  sku_name = "Basic"

  tags = local.common_tags
}