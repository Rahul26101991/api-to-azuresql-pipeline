variable "rg_name" {
  type        = string
  description = "name of resource group"
}

variable "location" {
  type        = string
  description = "Azure location of resources"
}

variable "db_server_name" {
  type        = string
  description = "db server name"
}

variable "sqlfw_rule_name" {
  type = string
  description = "details of client ip"
  default     = "AllowClientMachine"
}

variable "db_name" {
  type = string
  description = "name of database"
}

variable "mssql_version" {
  type = string
  description = "version details"
}