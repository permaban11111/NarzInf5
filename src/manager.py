from typing import List, Optional 
from src.models import Apartment, ApartmentSettlement, Bill, Parameters, Tenant, TenantSettlement, Transfer


class Manager:
    def __init__(self, parameters: Parameters):
        self.parameters = parameters 

        self.apartments = {}
        self.tenants = {}
        self.transfers = []
        self.bills = []
       
        self.load_data()

    def load_data(self):
        self.apartments = Apartment.from_json_file(self.parameters.apartments_json_path)
        self.tenants = Tenant.from_json_file(self.parameters.tenants_json_path)
        self.transfers = Transfer.from_json_file(self.parameters.transfers_json_path)
        self.bills = Bill.from_json_file(self.parameters.bills_json_path)

    def check_tenants_apartment_keys(self) -> bool:
        for tenant in self.tenants.values():
            if tenant.apartment not in self.apartments:
                return False
        return True
    
    def get_apartment_costs(
        self,
        apartment_key: str,
        year: Optional[int] = None,
        month: Optional[int] = None
    ) -> Optional[float]:
        if apartment_key not in self.apartments:
            return None
        
        if month is not None and not (1 <= month <= 12):
            raise ValueError("Month must be between 1 and 12")

        total = 0.0
        for bill in self.bills:
            if bill.apartment != apartment_key:
                continue
            if year is not None and bill.settlement_year != year:
                continue
            if month is not None and bill.settlement_month != month:
                continue
            total += bill.amount_pln

        return total

    def create_apartment_settlement(
        self,
        apartment_key: str,
        year: int,
        month: int
    ) -> Optional[ApartmentSettlement]:
        total_bills = self.get_apartment_costs(apartment_key, year, month)
        if total_bills is None:
            return None

        total_rent = 0.0
        total_due = total_rent + total_bills

        return ApartmentSettlement(
            apartment=apartment_key,
            month=month,
            year=year,
            total_rent_pln=total_rent,
            total_bills_pln=total_bills,
            total_due_pln=total_due
        )
    def create_tenant_settlements(
        self,
        apartment_settlement: ApartmentSettlement
    ) -> List[TenantSettlement]:
        apartment_tenants = [
            tenant for tenant in self.tenants.values()
            if tenant.apartment == apartment_settlement.apartment
        ]
        if not apartment_tenants:
            return []

        bills_share = apartment_settlement.total_bills_pln / len(apartment_tenants)
        rent_share = 0.0
        total_due = rent_share + bills_share
        balance = -total_due

        return [
            TenantSettlement(
                tenant=tenant.name,
                apartment_settlement=apartment_settlement.apartment,
                month=apartment_settlement.month,
                year=apartment_settlement.year,
                rent_pln=rent_share,
                bills_pln=bills_share,
                total_due_pln=total_due,
                balance_pln=balance
            )
            for tenant in apartment_tenants
        ]