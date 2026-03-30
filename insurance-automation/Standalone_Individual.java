package Adamjee;

import java.io.IOException;
import java.io.InputStream;
import java.net.URL;
import java.nio.file.Files;
import java.nio.file.Paths;
import java.nio.file.StandardCopyOption;
import java.util.List;

import org.testng.annotations.Test;

import com.microsoft.playwright.Locator;
import com.microsoft.playwright.Page;

import AlSagar.Configration_Alsagar;

public class Standalone_Individual extends Base {

	@Test
	public void Adamjee_individual() throws InterruptedException, IOException {

		Thread.sleep(1000);

		// Locator SingInBtn = page.locator("button[id='btnOpenLogin']");
		// SingInBtn.click();

		// ===============================================================================================

		// ==============================Login Page
		// =====================================================

		// Enter USer Name
		Thread.sleep(1000);
		Locator UserName = page.locator("input[name='ctl00$cphBody$ftxtUserName']");
		UserName.fill(Configration_Adamjee.USER_name);

		String USERNAME = UserName.inputValue();
		System.out.println(USERNAME + " : User Name Enter");

		// Enter Password
		Thread.sleep(1000);
		Locator Password = page.locator("input[name='ctl00$cphBody$ftxtPassword']");
		Password.fill(Configration_Adamjee.Password);

		String PASSWORD = Password.inputValue();
		System.out.println(PASSWORD + " : PassWord  Enter");

		// Click On Login Button

		Thread.sleep(1000);
		Locator LoginBtn = page.locator("input[name='ctl00$cphBody$fbtnLogin']");
		LoginBtn.click();

		System.out.println("Clcicked on Login Button");

		page.waitForURL("https://mportaluae.adamjeeinsurance.com/UserArea/DashBoard.aspx");

		// ===============================================================================================

		// ==============================DashBord
		// =====================================================

		Thread.sleep(3000);

		Locator Links = page.locator("div.blue ul.mega-menu li");

		List<Locator> alllinks = Links.all();

		for (Locator link : alllinks) {

			String text = link.innerText(); // get the button text
			if (text.contains("Transactions")) {
				link.click();

				System.out.println(" Click on Trnsactions Link");
				break;

			}
		}

		Locator PolicyEntry_Link1s = page.locator("div.sub-container.mega div.divTest1 ul li a.mega-unit.mega-hdr");

		List<Locator> policyEntry1 = PolicyEntry_Link1s.all();
		Thread.sleep(2000);

		for (Locator P_Entrylink1 : policyEntry1) {
			Thread.sleep(2000);

			String text = P_Entrylink1.innerText(); // get the button text
			if (text.contains("MOTOR")) {
				Thread.sleep(2000);
				P_Entrylink1.click();

				System.out.println("Click on PolicyEntry  Link");
				break;

			}

		}

		Locator PolicyEntry_Links = page.locator("div.divTest1 ul li div ul div li");

		List<Locator> policyEntry = PolicyEntry_Links.all();
		Thread.sleep(2000);

		for (Locator P_Entrylink : policyEntry) {
			Thread.sleep(2000);

			String text = P_Entrylink.innerText(); // get the button text
			if (text.contains("Comp Policy Entry")) {
				Thread.sleep(2000);
				P_Entrylink.click();

				System.out.println("Click on  PolicyEntry2  Link");
				break;

			}
		}

		page.waitForURL(
				"https://mportaluae.adamjeeinsurance.com/Transactions/ECT001_01.aspx?pSchemeCode=10001&pProdCode=10001");

		Locator TitlePage = page.locator("span[id='ctl00_flblPageTitle']");

		String Title_Page = TitlePage.innerText();

		System.out.println(Title_Page + " Title Nmae  is vilsable ");

		Locator product = page.locator("span[id='ctl00_cphContent_rblProduct'] label");

		List<Locator> Products = product.all();

		for (Locator ProductLabel : Products) {

			String text = ProductLabel.innerText(); // get the button text
			if (text.contains("Comprehensive")) {
				Thread.sleep(2000);
				boolean productDisvale = ProductLabel.isDisabled();
				boolean productuschecked = ProductLabel.isChecked();
				System.out.println(productDisvale + " Is Disbale ");
				System.out.println(productuschecked + " Is Checked ");

				System.out.println(" Product is check and Disbale ");
				break;

			}

		}

		Thread.sleep(2000);
		page.waitForSelector("span[id='ctl00_cphContent_rblCustomer'] span.btn.rbtnli");
		Locator customertype = page.locator("span[id='ctl00_cphContent_rblCustomer'] span.btn.rbtnli");

		List<Locator> customerType = customertype.all();

		for (Locator Customer_Tpe : customerType) {
			String Type = Customer_Tpe.innerText().trim();

			Thread.sleep(2000);

			if (Type.equalsIgnoreCase("Individual")) {
				Thread.sleep(2000);

				Locator input = Customer_Tpe.locator("input[id='ctl00_cphContent_rblCustomer_0']");
				// Locator input2 =
				// Customer_Tpe.locator("input[id='ctl00_cphContent_rblCustomer_1']");

				Thread.sleep(2000);
				if (input.isChecked()) {
					Thread.sleep(2000);

					System.out.println("👉 Individual already selected");
				} else {
					Thread.sleep(2000);

					input.click(); // agar nahi select to select karna hai
					Thread.sleep(2000);

					System.out.println("👉 Selected Individual manually");
					// Individual flow
				}
			}
		}

		// ============================= Reggistraion Place
		// ==============================

		Locator Place_Of_Registrian = page.locator("button[data-id='ctl00_cphContent_fddlRegEmirate']");
		Place_Of_Registrian.click();

		Locator allInputs = page.locator("div.dropdown-menu.open div.bs-searchbox input");

		// Print total inputs (for verification)
		System.out.println("Total inputs: " + allInputs.count());

		// Get 3rd input (index 2)
		Locator thirdInput = allInputs.nth(2);
		thirdInput.click(); // Or .fill("value") etc.
		thirdInput.fill("dubai");

		System.out.println("Enter Registration Place ");

		Thread.sleep(2000);
		Locator Place_Registred = page.locator("div.dropdown-menu.open ul[role='listbox'] li.active a span.text");
		String PAlce = Place_Registred.innerText();
		Place_Registred.click();

		System.out.println(PAlce + ": Registerd Place is Selected ");

		// ============================= TCF Number ==============================

		Thread.sleep(2000);

		Locator TCF_Number_Validate = page.locator("input[name='ctl00$cphContent$fntxtTcfNo']");

		TCF_Number_Validate.clear();
		TCF_Number_Validate.fill(Configration_Adamjee.TCF_Number);

		String TCFF = TCF_Number_Validate.inputValue();

		System.out.println(TCFF + " TCf Number Dsiplayed ");

		// ============================= Insured Name ==============================

		Thread.sleep(2000);
		Locator InsuredName = page.locator("input[name='ctl00$cphContent$ftxtInsuredName']");
		Thread.sleep(2000);

		InsuredName.fill(Configration_Adamjee.Insured_Name);

		String insu = InsuredName.inputValue();

		System.out.println(insu + " Insured Name is Dsiplayed ");

		// ============================= Same As Insured ==============================

		Thread.sleep(2000);

		Locator SameASInsured = page.locator("input[id='ctl00_cphContent_cbDefaultInsuredName']");

		SameASInsured.click();

		// =============================Driver Name ==============================

		Thread.sleep(2000);
		Locator driver_name = page.locator("input[name='ctl00$cphContent$ftxtDriverName']");

		boolean drivername = driver_name.isDisabled();
		boolean D_Nmae = driver_name.isVisible();
		System.out.println(drivername);
		System.out.println(D_Nmae);

		String DRIVER_NAME = driver_name.inputValue();

		System.out.println(DRIVER_NAME + " Driver  Name is Dsiplayed ");

		// =============================License Number ==============================

		Thread.sleep(2000);

		Locator licenece_NO = page.locator("input[name='ctl00$cphContent$ftxtLicenseNo']");

		licenece_NO.fill(Configration_Adamjee.License_Number);

		String LicenseN = licenece_NO.inputValue();

		System.out.println(LicenseN + " License number    is Dsiplayed ");

		// =============================License Issue Date
		// ==============================

		Thread.sleep(2000);

		// input[name='ctl00$cphContent$fdplLicenseIssueDate$fdplLicenseIssueDate_rtxtDate']
		Locator licenece_Issue_Date = page
				.locator("input[name='ctl00$cphContent$fdplLicenseIssueDate$fdplLicenseIssueDate_rtxtDate']");
		licenece_Issue_Date.fill(Configration_Adamjee.License_issue_Dates);

		page.locator("//span[text()='License Issue Date']").click();

		// =============================License Age ==============================

		Thread.sleep(4000);

		Locator License_Age = page.locator("input[name='ctl00$cphContent$ftxtLicenseAge']");

		boolean licenseage = License_Age.isDisabled();
		boolean license_age = License_Age.isVisible();
		System.out.println(licenseage);
		System.out.println(license_age);

		String LICENSE_AGE = License_Age.innerText();

		System.out.println(LICENSE_AGE + " License AGE    is Dsiplayed ");

		// =============================Claim Free ==============================

		Thread.sleep(2000);
		Locator cliamFreeYear = page.locator("button[data-id='ctl00_cphContent_fddlClaimYears']");
		cliamFreeYear.click();

		// Cliam Free Year slect under DropDown

		Thread.sleep(2000);
		Locator allInputss = page.locator("div.dropdown-menu.open div.bs-searchbox input");

		// Print total inputs (for verification)
		System.out.println("Total inputs: " + allInputss.count());

		// Get 3rd input (index 2)
		Locator SeventhInput = allInputss.nth(6);
		SeventhInput.click(); // Or .fill("value") etc.
		SeventhInput.fill("0-0");

		System.out.println("Enter Claim  ");

		Thread.sleep(2000);
		Locator ClamFree = page.locator("div.dropdown-menu.open ul[role='listbox'] li.active a span.text");
		Locator SecondInput = ClamFree.nth(1);
		String Claim_free = SecondInput.innerText();
		SecondInput.click();

		System.out.println(Claim_free + ": Claim Free Year  is Selected ");

		// ============================= License expire date
		// ==============================
		//

		Thread.sleep(2000);

		Locator License_expire_date = page
				.locator("input[name='ctl00$cphContent$fdpLicenseExpiryDate$fdpLicenseExpiryDate_rtxtDate']");

		License_expire_date.click();

		License_expire_date.fill(Configration_Adamjee.License_Expire_Dates);
		String LICENSE_EXPIRE = License_expire_date.inputValue();

		System.out.println(LICENSE_EXPIRE + " License Expire date    is Dsiplayed ");

		// ============================= Date Of date ==============================

		Thread.sleep(2000);
		Locator DATE_of_birth = page.locator("input[name='ctl00$cphContent$fdtpDob$fdtpDob_rtxtDate']");

		DATE_of_birth.fill(Configration_Adamjee.DOB);

		String DATE_OF_BIRT = DATE_of_birth.inputValue();

		System.out.println(DATE_OF_BIRT + " Date of Bith     is Dsiplayed ");

		// ============================= AGE ==================================

		Thread.sleep(5000);

		Locator AGE = page.locator("input[name='ctl00$cphContent$fnumInsrAge']");

		String agE = AGE.innerText();

		System.out.println(agE + " : AGE  is Dsiplayed ");

		// ================================================================================================

		Thread.sleep(2000);
		Locator DATE_of_births = page.locator("input[name='ctl00$cphContent$fdtpDob$fdtpDob_rtxtDate']");

		DATE_of_births.fill(Configration_Adamjee.DOB);

		String DATE_OF_BIRTs = DATE_of_births.inputValue();

		System.out.println(DATE_OF_BIRTs + " Date of Bith     is Dsiplayed ");

		// =============================================================================================

		Thread.sleep(5000);

		Locator AGEs = page.locator("input[name='ctl00$cphContent$fnumInsrAge']");

		String agEs = AGEs.inputValue();

		System.out.println(agEs + " : AGE  is Dsiplayed ");

		// ==================== Nationality =======================================

		Thread.sleep(3000);

		page.locator("//span[text()='Nationality']").click();

		Thread.sleep(2000);
		Locator Nationality = page.locator("button[data-id='ctl00_cphContent_fddlNationality']");
		Nationality.click();

		Thread.sleep(2000);
		Locator allINatioanlity = page.locator("div.dropdown-menu.open div.bs-searchbox input");

		// Print total inputs (for verification) System.out.println("Total inputs: "
		// + allINatioanlity.count());

		// Get 8rd input (index 7)
		Locator EightInput = allINatioanlity.nth(7);
		EightInput.click(); // Or .fill("value") etc.
		Thread.sleep(3000);
		EightInput.fill(Configration_Adamjee.Nationality);

		System.out.println("Enter Naationality in Input Filed ");

		Thread.sleep(2000);
		Locator nasnality = page.locator("div.dropdown-menu.open ul[role='listbox'] li.active a span.text");
		Locator firstInput = nasnality.nth(1);
		String Nastnalitys = firstInput.innerText();
		firstInput.click();

		System.out.println(Nastnalitys + ": Natioanlity is Selected ");

		// ==================== Mobile Number =======================================

		Thread.sleep(2000);

		Locator MobileNumber = page.locator("input[name='ctl00$cphContent$ftxtInsrMobile']");

		MobileNumber.fill(Configration_Adamjee.Mobile_number);

		String number = MobileNumber.inputValue();

		System.out.println(number + " : Mobile number  is Dsiplayed ");

		// ==================== Email ID =======================================

		Thread.sleep(2000);
		Locator Email = page.locator("input[name='ctl00$cphContent$ftxtInsrEmail']");

		Email.fill(Configration_Adamjee.Email_ID);

		String EMAIL_ID = Email.inputValue();

		System.out.println(EMAIL_ID + " : Email Id   is Dsiplayed ");

		// ==================== Policy From Date =======================================

		Thread.sleep(2000);
		Locator PolicyFM = page.locator("input[name='ctl00$cphContent$fdtpPolFmDt$fdtpPolFmDt_rtxtDate']");

		PolicyFM.fill(Configration_Adamjee.PolicyFromDate);

		String POLICY_FM = PolicyFM.inputValue();

		System.out.println(POLICY_FM + " : POlicy FM  is Dsiplayed ");

		// ==================== Policy TO Date =======================================

		Thread.sleep(2000);

		Locator Policy_To_Date = page.locator("input[name='ctl00$cphContent$fdtpPolToDt$fdtpPolToDt_rtxtDate']");

		String POLICY_TO_DATE = Policy_To_Date.inputValue();

		System.out.println(POLICY_TO_DATE + " : Policy to Date  is Dsiplayed ");

		// ==================== Emirate id =======================================

		Thread.sleep(2000);

		Locator Emirates_id = page.locator("input[name='ctl00$cphContent$ftxtEmiratesID']");
		Emirates_id.click();

		Thread.sleep(3000);
		Emirates_id.fill(Configration_Adamjee.Emirates_ID);
		
		page.locator("span[id='ctl00_cphContent_lblEmirate']").click();
		
		Locator Emirates_ids = page.locator("input[name='ctl00$cphContent$ftxtEmiratesID']");
		Emirates_ids.click();

		Thread.sleep(3000);
		Emirates_ids.fill(Configration_Adamjee.Emirates_ID);

		String Emirats = Emirates_id.inputValue();

		System.out.println(Emirats + " : Emairates Id  ");

		// ======================== Risk Rating =============================

		Thread.sleep(2000);
		Locator Risk_Rating = page.locator("//button[@data-id='ctl00_cphContent_fddlRiskRating']");
		Risk_Rating.click();

		Thread.sleep(2000);

		Locator all_Risk_Rating = page.locator("div.dropdown-menu.open div.bs-searchbox input");

		Locator NineInput = all_Risk_Rating.nth(9);
		NineInput.click(); // Or .fill("value") etc.
		Thread.sleep(3000);
		NineInput.fill(Configration_Adamjee.Risk_Rating);

		System.out.println("Enter Risk Rating  in Input Filed ");

		Thread.sleep(2000);

		Locator Risk = page.locator("div.dropdown-menu.open ul[role='listbox'] li.active a span.text");
		Locator RiskInput = Risk.nth(1);

		String RiskRating = RiskInput.innerText();
		RiskInput.click();

		System.out.println(RiskRating + ": Risk Rating is Selected ");

		// ======================== Place of Birth =============================
		Thread.sleep(2000);
		Locator Palce_of_Birth = page.locator("//button[@data-id='ctl00_cphContent_fddlPlaceofBirth']");
		Palce_of_Birth.click();

		Thread.sleep(2000);

		Locator all_Placeofbirth = page.locator("div.dropdown-menu.open div.bs-searchbox input");

		Locator TenthInput = all_Placeofbirth.nth(10);
		TenthInput.click(); // Or .fill("value") etc.
		Thread.sleep(3000);
		TenthInput.fill(Configration_Adamjee.Place_of_Birth);

		System.out.println("Enter Palce of Birth in Input Filed ");

		Thread.sleep(2000);

		Locator PlaceBirth = page.locator("div.dropdown-menu.open ul[role='listbox'] li.active a span.text");
		Locator PalceInput = PlaceBirth.nth(2);

		String PalceInputbirth = PalceInput.innerText();
		PalceInput.click();

		System.out.println(PalceInputbirth + ": Place of birth is Selected ");

		// ==================== Address =======================================

		Thread.sleep(3000);

		Locator Address = page.locator("//input[@name='ctl00$cphContent$ftxtAddress']");
		Address.click();
		Address.fill(Configration_Adamjee.Address);

		String AddressText = Address.inputValue();

		System.out.println(AddressText + "  :  Address");

		// ================= Profession / Source of Income
		// =======================================

		Thread.sleep(2000);
		Locator Profession = page.locator("//button[@data-id='ctl00_cphContent_fddlSourceofIncome']");
		Profession.click();

		Thread.sleep(2000);

		Locator all_Profession = page.locator("div.dropdown-menu.open div.bs-searchbox input");

		Locator eleenthInput = all_Profession.nth(11);
		eleenthInput.click(); // Or .fill("value") etc.
		Thread.sleep(3000);
		eleenthInput.fill(Configration_Adamjee.Proffessional);

		System.out.println("Enter profeesional in Input Filed ");

		Thread.sleep(2000);

		Locator Prof = page.locator("//span[@class='text' and text()='" + Configration_Adamjee.Proffessional + "']");

		// Locator ProfInput = Prof.nth(1);

		String ProfsInput = Prof.innerText();

		Prof.click();

		System.out.println(ProfsInput + ": Proffessional  is Selected ");

		// ================================= PEP =============================
		Thread.sleep(3000);
		String pepOption = Configration_Adamjee.PEP;
		System.out.println("DEBUG: PEP value from config = '" + pepOption + "'");

//		// Handle null or extra spaces safely
//		if (pepOption != null) {
//		    pepOption = pepOption.trim();
//		} else {
//		    pepOption = "No"; // default fallback
//		}

		// Locators
		Locator pepYes = page.locator("div[id='ctl00_cphContent_UpPEP'] label.toggle-on");
		Locator pepNo  = page.locator("div[id='ctl00_cphContent_UpPEP'] label.toggle-off");

		// Dynamic logic
		if (pepOption.equalsIgnoreCase("Yes")) {
		    pepYes.click();
		    System.out.println("PEP option selected: YES ✅");
		} else {
		   // pepNo.click();
		    System.out.println("PEP option selected: NO ❌");
		}


		// ================================= High Net Worth
		// =============================

		Thread.sleep(3000);
		String HighNet = Configration_Adamjee.High;

		Locator HighNetYes = page.locator("div[id='ctl00_cphContent_UpHighnetworth'] label.toggle-on");
		Locator HighNetNo = page.locator("div[id='ctl00_cphContent_UpHighnetworth']  label.toggle-off");

		if (HighNet.equalsIgnoreCase("Yes")) {
			HighNetYes.click();
			System.out.println("High Net Worth option selected: YES ✅");
		} else {
			//HighNetNo.click();
			System.out.println("High Net Worth option selected: NO ❌");
		}



		// ================================= Resident Person
		// =============================

		Thread.sleep(3000);

		String ResidetPersion = Configration_Adamjee.Personal_Resident;

		Locator PersonalResident_Yes = page.locator("div[id='ctl00_cphContent_UpResidentPerson'] label.toggle-on");
		Locator PersonalResident_No = page.locator("div[id='ctl00_cphContent_UpResidentPerson']  label.toggle-off");

		if (ResidetPersion.equalsIgnoreCase("Yes")) {
			PersonalResident_Yes.click();
			Thread.sleep(1000);
			 PersonalResident_No .click();
			System.out.println("High Net Worth option selected: YES ✅");
		} else {
			//PersonalResident_No.click();
		//	System.out.println("High Net Worth option selected: NO ❌");
		}

		//boolean isheckedd = page.isChecked("#ctl00_cphContent_UpResidentPerson");
		//System.out.println("Checkbox state after selection: " + isheckedd);

		// ==================== Chaiss Number =======================================

		Thread.sleep(2000);
		Locator Chachiss = page.locator("input[name='ctl00$cphContent$ftxtChassisNo']");
		Chachiss.click();

		Chachiss.fill(Configration_Adamjee.CHASSISSnUMBER);

		String ChaissNumber = Chachiss.inputValue();

		System.out.println(ChaissNumber + " : Chaiss Number  ");

		// ============================== Engine Number ==============================

		Thread.sleep(3000);

		Locator engine = page.locator("input[name='ctl00$cphContent$ftxtEngineNo']");

		engine.click();

		engine.fill(Configration_Adamjee.Engin_Numbber);

		String EngineNumber = engine.inputValue();
		System.out.println(EngineNumber + " :  Engine Number ");
		
		//========================== MAKE ====================================
		
		Thread.sleep(2000);
		Locator make = page.locator("span.filter-option.pull-left");

		System.out.println("Total inputs: " + make.count());

		// Get 10rd input (index 7)
		Locator tenthinput = make.nth(9);

		boolean MAKE = tenthinput.isVisible();
		System.out.println(MAKE);
		String MAKe = tenthinput.innerText();
		System.out.println(MAKe + " :  is Dsiplayed ");
		
		// ======================================== model ==============================

		Thread.sleep(2000);
		Locator model = page.locator("span.filter-option.pull-left");
		System.out.println("Total inputs: " + make.count());

		// Get 11rd input (index 10)
		Locator Eleventh = model.nth(10);

		boolean MODEL = Eleventh.isVisible();

		System.out.println(MODEL);

		String Modle = Eleventh.innerText();

		System.out.println(Modle + " :  is Dsiplayed ");
		
		
		
		// ===========================  Body Type =====================================

		Thread.sleep(2000);
		Locator B_Type = page.locator("span.filter-option.pull-left");
		System.out.println("Total inputs: " + make.count());

		// Get 12rd input (index 11)
		Locator Twelth = B_Type.nth(11);

		boolean Bodytype = Twelth.isVisible();

		System.out.println(Bodytype);

		String BODYTYPE = Twelth.innerText();

		System.out.println(BODYTYPE + " :  is Dsiplayed ");
		
		
		
		// ===================================== Model Year ================================

		Thread.sleep(2000);
		Locator Model_Year = page.locator("span.filter-option.pull-left");
		System.out.println("Total inputs: " + make.count());

		// Get 14rd input (index 13)
		Locator Foutheen = Model_Year.nth(13);

		boolean modelyear = Foutheen.isVisible();

		System.out.println(modelyear);

		String MODELYEAR = Foutheen.innerText();

		System.out.println(MODELYEAR + " :  is Dsiplayed ");

		
		//========================================== Seating Capacity =============================
		
		Thread.sleep(2000);

		Locator numberOfPassengers = page.locator("input[name='ctl00$cphContent$fntxtNoOfPassenger']");

		boolean passengerFieldDisabled = numberOfPassengers.isDisabled();
		boolean passengerFieldVisible = numberOfPassengers.isVisible();

		System.out.println(passengerFieldDisabled + " Is Disabled");
		System.out.println(passengerFieldVisible + " Is Visible");

		String passengerValue = numberOfPassengers.inputValue();

		System.out.println(passengerValue + " Number of Passengers is Displayed");
		
		
		//==================================== cyclinder Capacity ===========================
		
		Thread.sleep(2000);

		Locator cylinderCapacity = page.locator("span.filter-option.pull-left");
		System.out.println("Total filter options: " + cylinderCapacity.count());

		// Get specific cylinder capacity element (आपके pattern के अनुसार index number)
		Locator cylinderElement = cylinderCapacity.nth(17); // X = actual index number

		boolean cylinderVisible = cylinderElement.isVisible();
		System.out.println(cylinderVisible + " Is Visible");

		String cylinderValue = cylinderElement.innerText();
		System.out.println(cylinderValue + " : Cylinder Capacity is Displayed");

		
		// ================================== number of door ===========================
		
		Thread.sleep(2000);
		Locator numberOfDoors = page.locator("input[name='ctl00$cphContent$ftxtNoDoors']");

		boolean doorsDisabled = numberOfDoors.isDisabled();
		boolean doorsVisible = numberOfDoors.isVisible();
		System.out.println(doorsDisabled + " Is Disabled");
		System.out.println(doorsVisible + " Is Visible");

		String DOORS_VALUE = numberOfDoors.inputValue();
		System.out.println(DOORS_VALUE + " Number of Doors is Displayed");

		
		//============================ Trim ==============================
		
		Thread.sleep(2000);
		Locator Trims = page.locator("span.filter-option.pull-left");

		// Multiple elements हो सकते हैं, specific index use करना होगा
		System.out.println("Total filter options: " + Trims.count());

		// Specific element select करने के लिए (जैसा आपने किया था)
		Locator specificOption = Trims.nth(18); // First element
		boolean isVisible = specificOption.isVisible();
		System.out.println(isVisible + " Is Visible");

		String optionValue = specificOption.innerText();
		System.out.println(optionValue + " : Trim value is displayed");
		
		
		// ==================================== Engine Size ==========================
		
		Thread.sleep(3000);
		Locator Engin = page.locator("span.filter-option.pull-left");

		// Multiple elements हो सकते हैं, specific index use करना होगा
		System.out.println("Total filter options: " + Engin.count());

		// Specific element select करने के लिए (जैसा आपने किया था)
		Locator specificOptions = Engin.nth(19); // First element
		boolean isVisiblee = specificOptions.isVisible();
		System.out.println(isVisiblee + " Is Visible");

		String optionValuee = specificOptions.innerText();
		System.out.println(optionValuee + " : Engine Size value is displayed");

		//============================== Transmission ====================================
		
		
		Thread.sleep(3000);
		Locator Trans = page.locator("span.filter-option.pull-left");

		// Multiple elements हो सकते हैं, specific index use करना होगा
		System.out.println("Total filter options: " + Trans.count());

		// Specific element select करने के लिए (जैसा आपने किया था)
		Locator specificOptionss = Trans.nth(20); // First element
		boolean isVisiblees = specificOptionss.isVisible();
		System.out.println(isVisiblees + " Is Visible");

		String optionValueee = specificOptionss.innerText();
		System.out.println(optionValueee + " : Tranmission value is displayed");
		
		// ============================= Region ==============================
		
		Thread.sleep(3000);
		Locator Region = page.locator("span.filter-option.pull-left");

		// Multiple elements हो सकते हैं, specific index use करना होगा
		System.out.println("Total filter options: " + Region.count());

		// Specific element select करने के लिए (जैसा आपने किया था)
		Locator specific = Region.nth(21); // First element
		boolean Visiblees = specific.isVisible();
		System.out.println(Visiblees + " Is Visible");

		String OValue = specific.innerText();
		System.out.println(OValue + " : Region  value is displayed");
		
		// ============================= Color ==============================
		
		
		Thread.sleep(3000);
		Locator bodyColor = page.locator("button[data-id='ctl00_cphContent_fddlBodyColor']");
		bodyColor.click();

		// Dropdown open होने के बाद search input में value enter करना
		Thread.sleep(2000);
		Locator allInputsss = page.locator("div.dropdown-menu.open div.bs-searchbox input");

		// Print total inputs (for verification)
		System.out.println("Total inputs: " + allInputsss.count());

		// Specific input select करना (जैसा आपने किया था)
		Locator colorInput = allInputsss.nth(22); // या जो भी index हो
		colorInput.click();
		colorInput.fill("BIEGE"); // या जो भी color चाहिए

		System.out.println("Enter Body Color in Input Field");

		Thread.sleep(2000);
		Locator selectedColor = page.locator("div.dropdown-menu.open ul[role='listbox'] li.active a span.text");
		Locator firstInputs = selectedColor.nth(1);
		String colorText = firstInputs.innerText();
		firstInputs.click();

		System.out.println(colorText + ": Body Color is Selected");

		
		// ============================= Vehicle Value ==============================
		
		
		Thread.sleep(2000);
		Locator vehicleValue = page.locator("input[name='ctl00$cphContent$fntxtVehValue']");

		boolean vehicleValueDisabled = vehicleValue.isDisabled();
		boolean vehicleValueVisible = vehicleValue.isVisible();
		System.out.println(vehicleValueDisabled + " Is Disabled"); 
		System.out.println(vehicleValueVisible + " Is Visible");

		String VEHICLE_VALUE = vehicleValue.inputValue();
		System.out.println(VEHICLE_VALUE + " Vehicle Value is Displayed");
		
		
		// ============================= Use of Vehicle ==============================

		
		Thread.sleep(3000);
		Locator USe_Of_Vichle = page.locator("span.filter-option.pull-left");

		System.out.println("Total filter options: " + USe_Of_Vichle.count());

		// Specific element select करना (जैसा आपने make/model के लिए किया था)
		Locator specificSpans = USe_Of_Vichle.nth(24); // या जो भी index हो

		boolean spanVisibles = specificSpans.isVisible();
		System.out.println(spanVisibles);

		String spanValues = specificSpans.innerText();
		System.out.println(spanValues + " : Use of vechile Value is displayed");
		
		
		// ============================= Agency Repair ==============================

		
		Thread.sleep(3000);

		String Agency_Repire = Configration_Adamjee.AgencyRepire;

		Locator Agency_Yes = page.locator("div[id='ctl00_cphContent_UpdatePanel1'] label.toggle-on");
		Locator Agency_No = page.locator("div[id='ctl00_cphContent_UpdatePanel1']  label.toggle-off");
		
		boolean isDisabled = Agency_No.isDisabled();
		System.out.println("Agency toggle disabled: " + isDisabled);

		if (Agency_Repire.equalsIgnoreCase("Yes")) {
			
		
			
			 if (!Agency_Yes.isDisabled()) {
				 Agency_Yes.click();
				  System.out.println("✅ Agency  option changed to: YES");
				 
			//Thread.sleep(1000);
			 //PersonalResident_No .click();
			//System.out.println("High Net Worth option selected: YES ✅");
		
			 } else if (Agency_Repire.equalsIgnoreCase("No")) {
				    System.out.println("ℹ Default PEP option is NO — skipping click (disabled)");
			 }
			 // Case 3: Unexpected value
			 else {
			     System.out.println("⚠ Invalid PEP config value: " + Agency_Repire);
			 }
	}
	
		// ============================= Dyna Trade ==============================
		
		
		Thread.sleep(3000);

		String Dyna_Trdwe = Configration_Adamjee.Dyan_Trade;

		Locator Dyna_Trdwe_Yes = page.locator("div[id='ctl00_cphContent_UpdatePanel10'] label.toggle-on");
		Locator Dyna_Trdwe_No = page.locator("div[id='ctl00_cphContent_UpdatePanel10']  label.toggle-off");
		
		boolean issDisbled = Dyna_Trdwe_No.isDisabled();
		System.out.println("Agency toggle disabled: " + issDisbled);

		if (Dyna_Trdwe.equalsIgnoreCase("Yes")) {
			
		
			
			 if (!Dyna_Trdwe_Yes.isDisabled()) {
				 Dyna_Trdwe_Yes.click();
				  System.out.println("✅ Agency  option changed to: YES");
				 
			//Thread.sleep(1000);
			 //PersonalResident_No .click();
			//System.out.println("High Net Worth option selected: YES ✅");
		
			 } else if (Dyna_Trdwe.equalsIgnoreCase("No")) {
				    System.out.println("ℹ Default PEP option is NO — skipping click (disabled)");
			 }
			 // Case 3: Unexpected value
			 else {
			     System.out.println("⚠ Invalid PEP config value: " + Dyna_Trdwe);
			 }
	}

		
		// ============================= Rent a Car Coverage Required ==============================

		
		
		Thread.sleep(3000);

		String Rent_a_Car = Configration_Adamjee.Dyan_Trade;

		Locator Rent_a_Car_Yes = page.locator("div[id='ctl00_cphContent_updPnlRentCar'] label.toggle-on");
		Locator Rent_a_Car_No = page.locator("div[id='ctl00_cphContent_updPnlRentCar']  label.toggle-off");
		
		boolean Rent_a_CarISDibale = Rent_a_Car_No.isDisabled();
		System.out.println("Agency toggle disabled: " + Rent_a_CarISDibale);

		if (Rent_a_Car.equalsIgnoreCase("Yes")) {
			
		
			
			 if (!Rent_a_Car_Yes.isDisabled()) {
				 Rent_a_Car_Yes.click();
				  System.out.println("✅ Agency  option changed to: YES");
				 
			//Thread.sleep(1000);
			 //PersonalResident_No .click();
			//System.out.println("High Net Worth option selected: YES ✅");
		
			 } else if (Rent_a_Car.equalsIgnoreCase("No")) {
				    System.out.println("ℹ Default PEP option is NO — skipping click (disabled)");
			 }
			 // Case 3: Unexpected value
			 else {
			     System.out.println("⚠ Invalid PEP config value: " + Rent_a_Car);
			 }
	}

		// ============================= Vechile Weight ==============================
		
		
		Thread.sleep(2000);
		Locator weightEmpty = page.locator("input[name='ctl00$cphContent$ftxtWeightEmpty']");
		weightEmpty.click();

		weightEmpty.fill("1500"); // या जो भी weight value चाहिए

		String weightEmptyValue = weightEmpty.inputValue();
		System.out.println(weightEmptyValue + " : Weight Empty value entered");
		
		
		// ============================= Vechile Weight Full ==============================

		
		
		
		
		// Weight Full field click करना और value fill करना
		Thread.sleep(2000);
		Locator weightFull = page.locator("input[name='ctl00$cphContent$ftxtWeightFull']");
		weightFull.click();

		weightFull.fill("3500"); // या जो भी full weight value चाहिए

		String weightFullValue = weightFull.inputValue();
		System.out.println(weightFullValue + " : Weight Full value entered");
		
		
		
		// ============================ Mulkiya  document =====================================
		
		 Thread.sleep(2000);

		    Locator uploadInput = page.locator("input[name='ctl00$cphContent$fupMukhiyaUpload']");

       String filePath = "C:/Users/admin/Downloads/projectM/projectM/DocUpload/Saif_MULKIYA_FRONT.jpg";
       Thread.sleep(2000);                                  
       uploadInput.setInputFiles(Paths.get(filePath));
		
       
    // ============================ Driving Licenece  document =====================================
		
    		 Thread.sleep(2000);

    		    Locator uploadDriving = page.locator("input[name='ctl00$cphContent$fuDrivingLicense']");

           String filePaths = "C:/Users/admin/Downloads/projectM/projectM/DocUpload/Saif_DRIVING_LICENSE_FRONT_BACK.jpg";
           Thread.sleep(2000);                                  
           uploadDriving.setInputFiles(Paths.get(filePaths));
    		
           
           // ============================ Emirates id  document =====================================
           
           
           
           Thread.sleep(2000);

		    Locator uploadEmiretsId = page.locator("input[name='ctl00$cphContent$fuEmiratesId']");

      String filePathss = "C:/Users/admin/Downloads/projectM/projectM/DocUpload/Saif_EID_FRONT_BACK.jpg";
      Thread.sleep(2000);                                  
      uploadEmiretsId.setInputFiles(Paths.get(filePathss));
		
      
		
		
		// ============================= Calculate Premium ==============================

		Thread.sleep(2000);
		Locator step1Button = page.locator("input[name='ctl00$cphContent$fbtnStep1']");
		step1Button.click();

		System.out.println("Calculated Premium Is Clicked");
		
		
		// ============================= Radilo AED ==============================

		
		Thread.sleep(2000);
		Locator planRadioButton = page.locator("input[id='ctl00_cphContent_rbSelectPlan_10001']");
		planRadioButton.click();

		System.out.println("Plan 10001 selected");
		
		
		// ============================= Saved Quotation ==============================

		
		Thread.sleep(2000);
		Locator step2Button = page.locator("input[name='ctl00$cphContent$fbtnStep2']");
		step2Button.click();

		System.out.println("Saved Quotation");


		// ============================= Print PDF ==============================

		
		Thread.sleep(2000);
		Locator printButton = page.locator("input[name='ctl00$cphContent$fbtnPrint']");
		printButton.click();

		System.out.println("Print button clicked");

		Page newPage = page.waitForPopup(() -> {
			page.locator("input[value='Print Quote']").click();
		});

		// --- Wait until new page is loaded
		newPage.waitForLoadState();

		String pdfUrl = newPage.url();
		System.out.println("PDF URL => " + pdfUrl);

		String savePath = "C:/Users/admin/Downloads/projectM/projectM/downloads/Adamjee_motor-quote.pdf";

		URL url = new URL(pdfUrl);
		try (InputStream in = url.openStream()) {
			Files.copy(in, Paths.get(savePath), StandardCopyOption.REPLACE_EXISTING);
		}

		System.out.println("✅ PDF downloaded successfully at: " + savePath);	
}
	}
	


