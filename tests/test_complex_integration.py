

from src.manager import Manager
from src.models import Parameters
from src.models import Bill
from src.models import ApartmentSettlement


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