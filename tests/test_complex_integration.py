from src.manager import Manager
from src.models import ApartmentSettlement, Bill, Parameters, Tenant, TenantSettlement


def test_apartment_costs_with_optional_parameters():
    manager = Manager(Parameters())
    manager.bills.append(Bill(
        apartment='apart-polanka',
        date_due='2025-03-15',
        settlement_year=2025,
        settlement_month=2,
        amount_pln=1250.0,
        type='rent'
    ))

    manager.bills.append(Bill(
        apartment='apart-polanka',
        date_due='2024-03-15',
        settlement_year=2024,
        settlement_month=2,
        amount_pln=1150.0,
        type='rent'
    ))

    manager.bills.append(Bill(
        apartment='apart-polanka',
        date_due='2024-02-02',
        settlement_year=2024,
        settlement_month=1,
        amount_pln=222.0,
        type='electricity'
    ))

    costs = manager.get_apartment_costs('apartment-1', 2024, 1)
    assert costs is None

    costs = manager.get_apartment_costs('apart-polanka', 2024, 3)
    assert costs == 0.0

    costs = manager.get_apartment_costs('apart-polanka', 2024, 1)
    assert costs == 222.0

    costs = manager.get_apartment_costs('apart-polanka', 2025, 1)
    assert costs == 910.0
    
    costs = manager.get_apartment_costs('apart-polanka', 2024)
    assert costs == 1372.0

    costs = manager.get_apartment_costs('apart-polanka')
    assert costs == 3532.0

def test_get_apartment_costs():
    manager = Manager(Parameters())
    manager.bills.append(Bill(
        apartment='apart-polanka',
        date_due='2026-05-10',
        settlement_year=2026,
        settlement_month=5,
        amount_pln=300.0,
        type='rent'
    ))
    manager.bills.append(Bill(
        apartment='apart-polanka',
        date_due='2026-05-20',
        settlement_year=2026,
        settlement_month=5,
        amount_pln=150.0,
        type='electricity'
    ))

    assert manager.get_apartment_costs('nieistniejace-mieszkanie', 2026, 5) is None
    assert manager.get_apartment_costs('apart-polanka', 2026, 6) == 0.0
    assert manager.get_apartment_costs('apart-polanka', 2026, 5) == 450.0

def test_create_apartment_settlement():
    manager = Manager(Parameters())
    manager.bills.append(Bill(
        apartment='apart-polanka',
        date_due='2026-08-10',
        settlement_year=2026,
        settlement_month=8,
        amount_pln=320.0,
        type='electricity'
    ))
    manager.bills.append(Bill(
        apartment='apart-polanka',
        date_due='2026-08-15',
        settlement_year=2026,
        settlement_month=8,
        amount_pln=180.0,
        type='internet'
    ))

    settlement_with_bills = manager.create_apartment_settlement('apart-polanka', 2026, 8)
    assert settlement_with_bills is not None
    assert isinstance(settlement_with_bills, ApartmentSettlement)
    assert settlement_with_bills.apartment == 'apart-polanka'
    assert settlement_with_bills.year == 2026
    assert settlement_with_bills.month == 8
    assert settlement_with_bills.total_rent_pln == 0.0
    assert settlement_with_bills.total_bills_pln == 500.0
    assert settlement_with_bills.total_due_pln == 500.0

    settlement_no_bills = manager.create_apartment_settlement('apart-polanka', 2026, 9)
    assert settlement_no_bills is not None
    assert settlement_no_bills.apartment == 'apart-polanka'
    assert settlement_no_bills.year == 2026
    assert settlement_no_bills.month == 9
    assert settlement_no_bills.total_rent_pln == 0.0
    assert settlement_no_bills.total_bills_pln == 0.0
    assert settlement_no_bills.total_due_pln == 0.0

    settlement_missing = manager.create_apartment_settlement('nieistniejace-mieszkanie', 2026, 8)
    assert settlement_missing is None

def test_create_tenant_settlements():
    manager = Manager(Parameters())
    manager.bills.append(Bill(
        apartment='apart-polanka',
        date_due='2026-08-10',
        settlement_year=2026,
        settlement_month=8,
        amount_pln=600.0,
        type='electricity'
    ))
    apartment_settlement = manager.create_apartment_settlement('apart-polanka', 2026, 8)

    manager.tenants = {
        'jan': Tenant(
            name='Jan Kowalski',
            apartment='apart-polanka',
            room='room-1',
            rent_pln=1500.0,
            deposit_pln=1500.0,
            date_agreement_from='2026-01-01',
            date_agreement_to='2026-12-31'
        ),
        'anna': Tenant(
            name='Anna Nowak',
            apartment='apart-polanka',
            room='room-2',
            rent_pln=1400.0,
            deposit_pln=1400.0,
            date_agreement_from='2026-01-01',
            date_agreement_to='2026-12-31'
        )
    }
    settlements_two = manager.create_tenant_settlements(apartment_settlement)
    assert len(settlements_two) == 2
    assert all(isinstance(s, TenantSettlement) for s in settlements_two)
    assert settlements_two[0].tenant == 'Jan Kowalski'
    assert settlements_two[0].apartment_settlement == 'apart-polanka'
    assert settlements_two[0].year == 2026
    assert settlements_two[0].month == 8
    assert settlements_two[0].rent_pln == 0.0
    assert settlements_two[0].bills_pln == 300.0
    assert settlements_two[0].total_due_pln == 300.0
    assert settlements_two[0].balance_pln == -300.0
    assert settlements_two[1].tenant == 'Anna Nowak'
    assert settlements_two[1].bills_pln == 300.0
    assert settlements_two[1].total_due_pln == 300.0

    manager.tenants = {
        'jan': Tenant(
            name='Jan Kowalski',
            apartment='apart-polanka',
            room='room-1',
            rent_pln=1500.0,
            deposit_pln=1500.0,
            date_agreement_from='2026-01-01',
            date_agreement_to='2026-12-31'
        )
    }
    settlements_one = manager.create_tenant_settlements(apartment_settlement)
    assert len(settlements_one) == 1
    assert settlements_one[0].tenant == 'Jan Kowalski'
    assert settlements_one[0].bills_pln == 600.0
    assert settlements_one[0].total_due_pln == 600.0
    assert settlements_one[0].balance_pln == -600.0

    manager.tenants = {}
    settlements_empty = manager.create_tenant_settlements(apartment_settlement)
    assert settlements_empty == []
    assert len(settlements_empty) == 0