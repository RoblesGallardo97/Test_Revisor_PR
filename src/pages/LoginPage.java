package pages;

import org.openqa.selenium.By;
import org.openqa.selenium.WebDriver;

public class LoginPage {
    private WebDriver driver;
    private By btnLogin = By.xpath("/html/body/div[1]/form/button");

    public LoginPage(WebDriver driver) {
        this.driver = driver;
    }

    public void iniciarSesion() throws InterruptedException {
        Thread.sleep(5000);
        driver.findElement(btnLogin).click();
        System.out.println("Clic realizado");
    }
}
