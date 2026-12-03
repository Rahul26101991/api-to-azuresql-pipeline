terraform {
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "5.14.0"
    }

    http = {
      source  = "hashicorp/http"
      version = "3.4"
    }

  }
}

provider "azurerm" {
  features {

  }
}

