export default function AboutFooter() {
  return (
    <footer className="about-footer">
      <div className="about-footer-inner">
        <p className="about-footer-author">
          Built by <strong>Neeharika Shakthivelan</strong> — AI Engineer Intern Technical Assessment
          for PM Accelerator.
        </p>
        <div className="about-footer-pma">
          <h3>About PM Accelerator</h3>
          <p>
            PM Accelerator is a product management professional development company that helps
            aspiring and current product managers break into and grow in the field. Its programs
            include an interview bootcamp and certification, an AI product management bootcamp
            where participants build a real AI product alongside engineers, data scientists, and
            designers, and ongoing "power skills" training for working PMs. Members get access to
            mock interviews, job referrals, and a large global PM alumni community.
          </p>
          <a
            href="https://www.linkedin.com/school/pmaccelerator/"
            target="_blank"
            rel="noopener noreferrer"
          >
            View PM Accelerator on LinkedIn ↗
          </a>
        </div>
      </div>
    </footer>
  );
}