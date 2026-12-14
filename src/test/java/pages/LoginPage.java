package pages;

import java.time.Duration;
import org.apache.logging.log4j.LogManager;
import org.apache.logging.log4j.Logger;
import org.openqa.selenium.By;
import org.openqa.selenium.NoSuchElementException;
import org.openqa.selenium.TimeoutException;
import org.openqa.selenium.WebDriver;
import org.openqa.selenium.support.ui.ExpectedConditions;
import org.openqa.selenium.support.ui.WebDriverWait;

public class LoginPage {
    private static final Logger LOGGER = LogManager.getLogger(LoginPage.class);
    private final WebDriver driver;
    private final WebDriverWait wait;

    private final By usernameInput = By.id("username");
    private final By passwordInput = By.id("password");
    private final By loginButton = By.cssSelector("button[type='submit']");

    public LoginPage(WebDriver driver) {
        this.driver = driver;
        this.wait = new WebDriverWait(driver, Duration.ofSeconds(10));
    }

    public void login(String user, String pass) {
        try {
            wait.until(ExpectedConditions.visibilityOfElementLocated(usernameInput)).sendKeys(user);
            wait.until(ExpectedConditions.visibilityOfElementLocated(passwordInput)).sendKeys(pass);
            wait.until(ExpectedConditions.elementToBeClickable(loginButton)).click();
            LOGGER.info("Login ejecutado correctamente para el usuario: {}", user);
        } catch (TimeoutException | NoSuchElementException e) {
            LOGGER.error("Elemento no disponible en LoginPage: {}", e.getMessage(), e);
            throw e;
        }
    }
}
